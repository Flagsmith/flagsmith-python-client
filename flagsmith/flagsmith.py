import logging
import typing
from copy import deepcopy
from datetime import datetime
from urllib.parse import urljoin

import requests
from flag_engine import engine
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from flagsmith.analytics import (
    DEFAULT_EVENTS_CLOSE_TIMEOUT_SECONDS,
    FLAG_EXPOSURE_EVENT,
    AnalyticsProcessor,
    EventProcessor,
    EventProcessorConfig,
)
from flagsmith.exceptions import FlagsmithAPIError, FlagsmithClientError
from flagsmith.local_evaluation import LocalEvaluation
from flagsmith.mappers import (
    map_context_and_identity_data_to_context,
    map_environment_document_to_environment_updated_at,
    map_segment_results_to_identity_segments,
    resolve_trait_values,
)
from flagsmith.models import DefaultFlag, Flag, Flags, Segment
from flagsmith.offline_handlers import OfflineHandler
from flagsmith.polling_manager import EnvironmentDataPollingManager
from flagsmith.streaming_manager import EventStreamManager
from flagsmith.types import (
    ApplicationMetadata,
    JsonType,
    StreamEvent,
    TraitMapping,
)
from flagsmith.utils.identities import generate_identity_data
from flagsmith.version import DEFAULT_USER_AGENT

logger = logging.getLogger(__name__)

DEFAULT_API_URL = "https://edge.api.flagsmith.com/api/v1/"
DEFAULT_REALTIME_API_URL = "https://realtime.flagsmith.com/"


class Flagsmith:
    """A Flagsmith client.

    Provides an interface for interacting with the Flagsmith http API.

    Basic Usage::

      >>> from flagsmith import Flagsmith
      >>> flagsmith = Flagsmith(environment_key="<your API key>")
      >>> environment_flags = flagsmith.get_environment_flags()
      >>> feature_enabled = environment_flags.is_feature_enabled("foo")
      >>> identity_flags = flagsmith.get_identity_flags("identifier", {"foo": "bar"})
      >>> feature_enabled_for_identity = identity_flags.is_feature_enabled("foo")
    """

    def __init__(
        self,
        environment_key: typing.Optional[str] = None,
        api_url: typing.Optional[str] = None,
        realtime_api_url: typing.Optional[str] = None,
        analytics_url: typing.Optional[str] = None,
        custom_headers: typing.Optional[typing.Dict[str, typing.Any]] = None,
        request_timeout_seconds: typing.Optional[int] = 10,
        enable_local_evaluation: bool = False,
        environment_refresh_interval_seconds: typing.Union[int, float] = 60,
        retries: typing.Optional[Retry] = None,
        enable_analytics: bool = False,
        enable_events: bool = False,
        event_processor_config: typing.Optional[EventProcessorConfig] = None,
        default_flag_handler: typing.Optional[
            typing.Callable[[str], DefaultFlag]
        ] = None,
        proxies: typing.Optional[typing.Dict[str, str]] = None,
        offline_mode: bool = False,
        offline_handler: typing.Optional[OfflineHandler] = None,
        enable_realtime_updates: bool = False,
        application_metadata: typing.Optional[ApplicationMetadata] = None,
        global_traits: typing.Optional[TraitMapping] = None,
    ):
        """
        :param environment_key: The environment key obtained from Flagsmith interface.
            Required unless offline_mode is True.
        :param api_url: Override the URL of the Flagsmith API to communicate with
        :param realtime_api_url: Override the URL of the Flagsmith real-time API
        :param analytics_url: Override the URL used for flag analytics requests when
            enable_analytics is True. When unset, analytics are posted to
            ``<api_url>/analytics/flags/``. Set this when api_url points at a host that
            does not handle analytics (for example, the Edge Proxy) so analytics can be
            sent directly to the core Flagsmith API.
        :param custom_headers: Additional headers to add to requests made to the
            Flagsmith API
        :param request_timeout_seconds: Number of seconds to wait for a request to
            complete before terminating the request
        :param enable_local_evaluation: Enables local evaluation of flags
        :param environment_refresh_interval_seconds: If using local evaluation,
            specify the interval period between refreshes of local environment data
        :param retries: a urllib3.Retry object to use on all http requests to the
            Flagsmith API
        :param enable_analytics: if enabled, sends additional requests to the Flagsmith
            API to power flag analytics charts
        :param enable_events: if enabled, starts an event processor that buffers
            and sends events (custom and flag-exposure) to the Flagsmith events
            API, powering experimentation analytics. Call ``close`` when the
            application shuts down: events still buffered at exit are lost.
        :param event_processor_config: optional configuration for the event
            processor (URL override for self-hosted, buffer/flush tuning). Only
            valid when ``enable_events=True``.
        :param default_flag_handler: callable which will be used in the case where
            flags cannot be retrieved from the API or a non-existent feature is
            requested
        :param proxies: as per https://requests.readthedocs.io/en/latest/api/#requests.Session.proxies
        :param offline_mode: sets the client into offline mode. Relies on offline_handler for
            evaluating flags.
        :param offline_handler: provide a handler for offline logic. Used to get environment
            document from another source when in offline_mode. Works in place of
            default_flag_handler if offline_mode is not set and using remote evaluation.
        :param enable_realtime_updates: Use real-time functionality via SSE as opposed to polling the API
        :param application_metadata: Optional metadata about the client application.
        :param global_traits: Default traits for identity evaluations, segment lookups
            and events. Copied at initialization; per-call traits override matching
            keys, including None and transient trait envelopes. Remote evaluations
            persist these traits unless marked transient, like per-call traits.
        """

        self._global_traits: TraitMapping = deepcopy(dict(global_traits or {}))
        self.offline_mode = offline_mode
        self.enable_local_evaluation = enable_local_evaluation
        self.environment_refresh_interval_seconds = environment_refresh_interval_seconds
        self.offline_handler = offline_handler
        self.default_flag_handler = default_flag_handler
        self.enable_realtime_updates = enable_realtime_updates
        self._analytics_processor: typing.Optional[AnalyticsProcessor] = None
        self._event_processor: typing.Optional[EventProcessor] = None
        self._local_evaluation: typing.Optional[LocalEvaluation] = None
        self._environment_updated_at: typing.Optional[datetime] = None

        # argument validation
        if offline_mode and not offline_handler:
            raise ValueError("offline_handler must be provided to use offline mode.")
        elif default_flag_handler and offline_handler:
            raise ValueError(
                "Cannot use both default_flag_handler and offline_handler."
            )

        if enable_realtime_updates and not enable_local_evaluation:
            raise ValueError(
                "Can only use realtime updates when running in local evaluation mode."
            )

        if event_processor_config is not None and not enable_events:
            raise ValueError(
                "event_processor_config can only be set when enable_events=True."
            )

        if self.offline_handler:
            self._local_evaluation = LocalEvaluation.from_environment_document(
                self.offline_handler.get_environment()
            )

        if not self.offline_mode:
            if not environment_key:
                raise ValueError("environment_key is required.")

            self.session = requests.Session()
            self.session.headers.update(
                self._get_headers(
                    environment_key=environment_key,
                    application_metadata=application_metadata,
                    custom_headers=custom_headers,
                )
            )
            self.session.proxies.update(proxies or {})
            retries = retries or Retry(total=3, backoff_factor=0.1)

            self.api_url = self._ensure_trailing_slash(api_url or DEFAULT_API_URL)
            self.realtime_api_url = self._ensure_trailing_slash(
                realtime_api_url or DEFAULT_REALTIME_API_URL
            )
            self.analytics_url = (
                self._ensure_trailing_slash(analytics_url) if analytics_url else None
            )

            self.request_timeout_seconds = request_timeout_seconds
            self.session.mount(self.api_url, HTTPAdapter(max_retries=retries))

            self.environment_flags_url = urljoin(self.api_url, "flags/")
            self.identities_url = urljoin(self.api_url, "identities/")
            self.environment_url = urljoin(self.api_url, "environment-document/")

            if self.enable_local_evaluation:
                if not environment_key.startswith("ser."):
                    raise ValueError(
                        "In order to use local evaluation, please generate a server key "
                        "in the environment settings page."
                    )

                self._initialise_local_evaluation()

            self._initialise_analytics(
                environment_key=environment_key,
                enable_analytics=enable_analytics,
                analytics_url=self.analytics_url,
            )
            self._initialise_events(
                environment_key=environment_key,
                enable_events=enable_events,
                event_processor_config=event_processor_config,
            )

    def _with_global_traits(
        self, traits: typing.Optional[TraitMapping]
    ) -> typing.Optional[TraitMapping]:
        if not self._global_traits:
            return traits
        return {**self._global_traits, **(traits or {})}

    @staticmethod
    def _ensure_trailing_slash(url: str) -> str:
        return url if url.endswith("/") else f"{url}/"

    def _initialise_analytics(
        self,
        environment_key: str,
        enable_analytics: bool,
        analytics_url: typing.Optional[str] = None,
    ) -> None:
        if enable_analytics:
            self._analytics_processor = AnalyticsProcessor(
                environment_key,
                self.api_url,
                timeout=self.request_timeout_seconds,
                analytics_url=analytics_url,
            )

    def _initialise_events(
        self,
        environment_key: str,
        enable_events: bool,
        event_processor_config: typing.Optional[EventProcessorConfig],
    ) -> None:
        if enable_events:
            self._event_processor = EventProcessor(
                config=event_processor_config or EventProcessorConfig(),
                environment_key=environment_key,
            )

    def _initialise_local_evaluation(self) -> None:
        # To ensure that the environment is set before allowing subsequent
        # method calls, update the environment manually.
        self.update_environment()
        if self.enable_realtime_updates:
            if not self._local_evaluation:
                raise ValueError("Unable to get environment from API key")

            environment_key = self._local_evaluation.context["environment"]["key"]
            stream_url = urljoin(
                self.realtime_api_url,
                f"sse/environments/{environment_key}/stream",
            )

            self.event_stream_thread = EventStreamManager(
                stream_url=stream_url,
                on_event=self.handle_stream_event,
                daemon=True,
            )

            self.event_stream_thread.start()

        else:
            self.environment_data_polling_manager_thread = (
                EnvironmentDataPollingManager(
                    main=self,
                    refresh_interval_seconds=self.environment_refresh_interval_seconds,
                    daemon=True,
                )
            )

            self.environment_data_polling_manager_thread.start()

    def handle_stream_event(self, event: StreamEvent) -> None:
        if not (environment_updated_at := self._environment_updated_at):
            raise ValueError(
                "Cannot handle stream events before retrieving initial environment"
            )
        if event["updated_at"] > environment_updated_at:
            self.update_environment()

    def get_environment_flags(self) -> Flags:
        """
        Get all the default for flags for the current environment.

        :return: Flags object holding all the flags for the current environment.
        """
        if (
            self.offline_mode or self.enable_local_evaluation
        ) and self._local_evaluation:
            return self._get_environment_flags_from_document()
        return self._get_environment_flags_from_api()

    def get_identity_flags(
        self,
        identifier: str,
        traits: typing.Optional[TraitMapping] = None,
        *,
        transient: bool = False,
    ) -> Flags:
        """
        Get all the flags for the current environment for a given identity. Will also
        upsert all traits to the Flagsmith API for future evaluations. Providing a
        trait with a value of None will remove the trait from the identity if it exists.

        :param identifier: a unique identifier for the identity in the current
            environment, e.g. email address, username, uuid
        :param traits: a dictionary of traits to add / update on the identity in
            Flagsmith, e.g. `{"num_orders": 10}`. Envelope traits you don't want persisted
            in a dictionary with `"transient"` and `"value"` keys, e.g.
            `{"num_orders": 10, "color": {"value": "pink", "transient": True}}`.
        :param transient: if `True`, the identity won't get persisted
        :return: Flags object holding all the flags for the given identity.
        """
        traits = self._with_global_traits(traits) or {}
        if (
            self.offline_mode or self.enable_local_evaluation
        ) and self._local_evaluation:
            return self._get_identity_flags_from_document(identifier, traits)
        return self._get_identity_flags_from_api(
            identifier,
            traits,
            transient=transient,
        )

    def get_identity_segments(
        self,
        identifier: str,
        traits: typing.Optional[typing.Mapping[str, engine.ContextValue]] = None,
    ) -> typing.List[Segment]:
        """
        Get a list of segments that the given identity is in.

        :param identifier: a unique identifier for the identity in the current
            environment, e.g. email address, username, uuid
        :param traits: a dictionary of traits to add / update on the identity in
            Flagsmith, e.g. {"num_orders": 10}
        :return: list of Segment objects that the identity is part of.
        """
        if not (local_evaluation := self._local_evaluation):
            raise FlagsmithClientError(
                "Local evaluation required to obtain identity segments."
            )

        context = map_context_and_identity_data_to_context(
            context=local_evaluation.context,
            identifier=identifier,
            traits=self._with_global_traits(traits),
        )

        evaluation_result = engine.get_evaluation_result(
            context=context,
        )

        return map_segment_results_to_identity_segments(evaluation_result["segments"])

    def get_experiment_flag(
        self,
        feature_name: str,
        identifier: str,
        traits: typing.Optional[TraitMapping] = None,
    ) -> typing.Union[DefaultFlag, Flag]:
        """
        Resolve a flag for an identity and record an exposure event.

        The exposure event's ``value`` is the flag's variant key. It is only
        sent when the flag exists, is enabled and the identity is enrolled in
        the feature's experiment (``flag.experiment.in_experiment``) with a
        variant; any
        other outcome is logged and skipped to keep experimentation data
        clean. A `DefaultFlag` served via the `default_flag_handler` counts
        as the feature not existing.
        """
        if not self._event_processor:
            raise ValueError("Events must be enabled to use experiment flags.")
        flag = self.get_identity_flags(identifier, traits).get_flag(feature_name)
        if not isinstance(flag, Flag):
            logger.debug(
                "Not sending %s for feature %s: feature not found.",
                FLAG_EXPOSURE_EVENT,
                feature_name,
            )
        elif not flag.enabled:
            logger.debug(
                "Not sending %s for feature %s: feature is disabled.",
                FLAG_EXPOSURE_EVENT,
                feature_name,
            )
        elif not (flag.experiment and flag.experiment.in_experiment):
            logger.debug(
                "Not sending %s for feature %s: identity is not in a running experiment.",
                FLAG_EXPOSURE_EVENT,
                feature_name,
            )
        elif flag.variant is None:
            logger.debug(
                "Not sending %s for feature %s: flag has no variant.",
                FLAG_EXPOSURE_EVENT,
                feature_name,
            )
        else:
            self.track_exposure_event(
                feature_name=feature_name,
                identifier=identifier,
                value=flag.variant,
                traits=traits,
                metadata={"experiment_id": flag.experiment.id},
            )
        return flag

    def track_event(
        self,
        event: str,
        identifier: typing.Optional[str] = None,
        value: typing.Optional[typing.Union[str, int, float, bool]] = None,
        traits: typing.Optional[TraitMapping] = None,
        metadata: typing.Optional[typing.Dict[str, typing.Any]] = None,
    ) -> None:
        if not self._event_processor:
            raise ValueError("Events must be enabled to track events.")
        if event.startswith("$") and event != FLAG_EXPOSURE_EVENT:
            raise ValueError(
                f'Event name "{event}" uses the reserved "$" prefix '
                "but is not a known system event."
            )
        self._event_processor.track_event(
            event=event,
            identifier=identifier,
            value=value,
            traits=resolve_trait_values(self._with_global_traits(traits)),
            metadata=metadata,
        )

    def track_exposure_event(
        self,
        feature_name: str,
        identifier: typing.Optional[str] = None,
        value: typing.Optional[typing.Union[str, int, float, bool]] = None,
        traits: typing.Optional[TraitMapping] = None,
        metadata: typing.Optional[typing.Dict[str, typing.Any]] = None,
    ) -> None:
        if not self._event_processor:
            raise ValueError("Events must be enabled to track exposure events.")
        if not identifier:
            logger.warning(
                "Not sending %s for feature %s: an exposure requires an"
                " identifier to reconcile with conversion events.",
                FLAG_EXPOSURE_EVENT,
                feature_name,
            )
            return
        self._event_processor.track_exposure_event(
            feature_name=feature_name,
            identifier=identifier,
            value=value,
            traits=resolve_trait_values(self._with_global_traits(traits)),
            metadata=metadata,
        )

    def flush_events(self) -> None:
        """
        Send the events tracked so far, and return once each of them has been
        delivered, dropped, or kept for the next send, retries included. Does
        nothing when events are not enabled, or once the client is closed.
        """
        if not self._event_processor:
            logger.warning("Not flushing events: events are not enabled.")
            return
        self._event_processor.flush()

    def close(
        self, timeout_seconds: float = DEFAULT_EVENTS_CLOSE_TIMEOUT_SECONDS
    ) -> None:
        """
        Stop the client's background work, and send the buffered events. Events
        tracked afterwards are not sent. Calling it again does nothing.

        The client does not close itself at exit: when events are enabled, call
        this when the application shuts down, or events still buffered are lost.

        :param timeout_seconds: how long to wait for the buffered events to be
            sent. Events not sent by then are lost.
        """
        self._stop_background_work()
        if self._event_processor:
            self._event_processor.close(timeout_seconds)

    def _stop_background_work(self) -> None:
        if hasattr(self, "environment_data_polling_manager_thread"):
            self.environment_data_polling_manager_thread.stop()

        if hasattr(self, "event_stream_thread"):
            self.event_stream_thread.stop()

    def update_environment(self) -> None:
        try:
            environment_data = self._get_json_response(
                self.environment_url, method="GET"
            )
        except FlagsmithAPIError:
            logger.exception("Error retrieving environment document from API")
        else:
            try:
                self._local_evaluation = LocalEvaluation.from_environment_document(
                    environment_data
                )
                self._environment_updated_at = (
                    map_environment_document_to_environment_updated_at(
                        environment_data,
                    )
                )
            except (KeyError, TypeError, ValueError):
                logger.exception("Error parsing environment document")

    def _get_headers(
        self,
        environment_key: str,
        application_metadata: typing.Optional[ApplicationMetadata],
        custom_headers: typing.Optional[typing.Dict[str, typing.Any]],
    ) -> typing.Dict[str, str]:
        headers = {
            "X-Environment-Key": environment_key,
            "User-Agent": DEFAULT_USER_AGENT,
        }
        if application_metadata:
            if name := application_metadata.get("name"):
                headers["Flagsmith-Application-Name"] = name
            if version := application_metadata.get("version"):
                headers["Flagsmith-Application-Version"] = version
        headers.update(custom_headers or {})
        return headers

    def _get_environment_flags_from_document(self) -> Flags:
        if (local_evaluation := self._local_evaluation) is None:
            raise TypeError("No environment present")

        return Flags(
            flags=dict(local_evaluation.environment_flags),
            default_flag_handler=self.default_flag_handler,
            _analytics_processor=self._analytics_processor,
        )

    def _get_identity_flags_from_document(
        self,
        identifier: str,
        traits: TraitMapping,
    ) -> Flags:
        if (local_evaluation := self._local_evaluation) is None:
            raise TypeError("No environment present")

        context, overrides_index = local_evaluation.get_identity_context(
            identifier=identifier,
            traits=traits,
        )
        # Lazy: defer per-feature evaluation until the caller actually reads
        # a flag. Hot for callers that only read one or a few flags out of a
        # large environment.
        return Flags.from_evaluation_context(
            context=context,
            overrides_index=overrides_index,
            flag_dependent_features=local_evaluation.flag_dependent_features,
            analytics_processor=self._analytics_processor,
            default_flag_handler=self.default_flag_handler,
        )

    def _get_environment_flags_from_api(self) -> Flags:
        try:
            json_response: typing.List[typing.Mapping[str, JsonType]] = (
                self._get_json_response(url=self.environment_flags_url, method="GET")
            )
            return Flags.from_api_flags(
                api_flags=json_response,
                analytics_processor=self._analytics_processor,
                default_flag_handler=self.default_flag_handler,
            )
        except FlagsmithAPIError:
            if self.offline_handler:
                return self._get_environment_flags_from_document()
            elif self.default_flag_handler:
                return Flags(default_flag_handler=self.default_flag_handler)
            raise

    def _get_identity_flags_from_api(
        self,
        identifier: str,
        traits: TraitMapping,
        *,
        transient: bool = False,
    ) -> Flags:
        request_body = generate_identity_data(
            identifier,
            traits,
            transient=transient,
        )
        try:
            json_response: typing.Dict[str, typing.List[typing.Dict[str, JsonType]]] = (
                self._get_json_response(
                    url=self.identities_url,
                    method="POST",
                    body=request_body,
                )
            )
            return Flags.from_api_flags(
                api_flags=json_response["flags"],
                analytics_processor=self._analytics_processor,
                default_flag_handler=self.default_flag_handler,
            )
        except FlagsmithAPIError:
            if self.offline_handler:
                return self._get_identity_flags_from_document(identifier, traits)
            elif self.default_flag_handler:
                return Flags(default_flag_handler=self.default_flag_handler)
            raise

    def _get_json_response(
        self,
        url: str,
        method: str,
        body: typing.Optional[JsonType] = None,
    ) -> typing.Any:
        try:
            request_method = getattr(self.session, method.lower())
            response = request_method(
                url, json=body, timeout=self.request_timeout_seconds
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise FlagsmithAPIError(
                "Unable to get valid response from Flagsmith API."
            ) from e

    def __del__(self) -> None:
        self._stop_background_work()
        if self._event_processor:
            self._event_processor.stop()
