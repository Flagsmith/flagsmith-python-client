import atexit
import json
import logging
import threading
import typing
from dataclasses import dataclass
from datetime import datetime

from requests_futures.sessions import FuturesSession  # type: ignore

from flagsmith.version import DEFAULT_USER_AGENT, __version__

logger = logging.getLogger(__name__)

ANALYTICS_ENDPOINT: typing.Final[str] = "analytics/flags/"

# Used to control how often we send data(in seconds)
ANALYTICS_TIMER: typing.Final[int] = 10

FLAG_EXPOSURE_EVENT: typing.Final[str] = "$flag_exposure"

DEFAULT_EVENT_API_URL: typing.Final[str] = "https://events.api.flagsmith.com/"

session = FuturesSession(max_workers=4)


class AnalyticsProcessor:
    """
    AnalyticsProcessor is used to track how often individual Flags are evaluated within
    the Flagsmith SDK. Docs: https://docs.flagsmith.com/advanced-use/flag-analytics.
    """

    def __init__(
        self,
        environment_key: str,
        base_api_url: str,
        timeout: typing.Optional[int] = 3,
        analytics_url: typing.Optional[str] = None,
    ):
        """
        Initialise the AnalyticsProcessor to handle sending analytics on flag usage to
        the Flagsmith API.

        :param environment_key: environment key obtained from the Flagsmith UI
        :param base_api_url: base api url to override when using self hosted version
        :param timeout: used to tell requests to stop waiting for a response after a
            given number of seconds
        :param analytics_url: full URL of the flag analytics endpoint, used to override
            the default ``<base_api_url>/analytics/flags/``. Intended for deployments
            where flag evaluation traffic and analytics traffic must go to different
            hosts (for example, evaluating through the Edge Proxy while sending
            analytics to the core API).
        """
        self.analytics_endpoint = analytics_url or (base_api_url + ANALYTICS_ENDPOINT)
        self.environment_key = environment_key
        self._last_flushed = datetime.now()
        self.analytics_data: typing.MutableMapping[str, typing.Any] = {}
        self.timeout = timeout or 3
        self._lock = threading.Lock()

    def flush(self) -> None:
        """
        Sends all the collected data to the api asynchronously and resets the timer
        """

        with self._lock:
            if not self.analytics_data:
                return
            analytics_data = self.analytics_data
            self.analytics_data = {}
            self._last_flushed = datetime.now()

        data = json.dumps(analytics_data)
        try:
            session.post(
                self.analytics_endpoint,
                data=data,
                timeout=self.timeout,
                headers={
                    "X-Environment-Key": self.environment_key,
                    "Content-Type": "application/json",
                },
            )
        except Exception:
            with self._lock:
                for feature_name, count in analytics_data.items():
                    self.analytics_data[feature_name] = (
                        self.analytics_data.get(feature_name, 0) + count
                    )
            raise

    def track_feature(self, feature_name: str) -> None:
        with self._lock:
            self.analytics_data[feature_name] = (
                self.analytics_data.get(feature_name, 0) + 1
            )
            should_flush = (
                datetime.now() - self._last_flushed
            ).seconds > ANALYTICS_TIMER
        if should_flush:
            self.flush()


class ExposureKey(typing.NamedTuple):
    feature_name: typing.Optional[str]
    identifier: typing.Optional[str]
    value: typing.Optional[str]


@dataclass
class EventProcessorConfig:
    events_api_url: str = DEFAULT_EVENT_API_URL
    max_buffer_items: int = 1000
    flush_interval_seconds: float = 10.0


class EventProcessor:
    """
    Buffered event processor that batches custom events and POSTs them to the
    Flagsmith event endpoint. Flushes on a background timer or when the buffer
    fills.
    """

    def __init__(
        self,
        config: EventProcessorConfig,
        environment_key: str,
    ) -> None:
        url = config.events_api_url
        if not url.endswith("/"):
            url = f"{url}/"
        self._batch_endpoint = f"{url}v1/events"
        self._environment_key = environment_key
        self._max_buffer = config.max_buffer_items
        self._flush_interval_seconds = config.flush_interval_seconds

        self._buffer: typing.List[typing.Dict[str, typing.Any]] = []
        self._buffered_exposure_keys: typing.Set[ExposureKey] = set()
        self._lock = threading.Lock()
        self._timer: typing.Optional[threading.Timer] = None

    def track_event(
        self,
        event: str,
        identifier: typing.Optional[str] = None,
        value: typing.Optional[typing.Union[str, int, float, bool]] = None,
        traits: typing.Optional[typing.Dict[str, typing.Any]] = None,
        metadata: typing.Optional[typing.Dict[str, typing.Any]] = None,
    ) -> None:
        self._buffer_event(
            event=event,
            feature_name=None,
            identifier=identifier,
            value=value,
            traits=traits,
            metadata=metadata,
        )

    def track_exposure_event(
        self,
        feature_name: str,
        identifier: typing.Optional[str] = None,
        value: typing.Optional[typing.Union[str, int, float, bool]] = None,
        traits: typing.Optional[typing.Dict[str, typing.Any]] = None,
        metadata: typing.Optional[typing.Dict[str, typing.Any]] = None,
    ) -> None:
        self._buffer_event(
            event=FLAG_EXPOSURE_EVENT,
            feature_name=feature_name,
            identifier=identifier,
            value=value,
            traits=traits,
            metadata=metadata,
        )

    def _buffer_event(
        self,
        event: str,
        feature_name: typing.Optional[str],
        identifier: typing.Optional[str],
        value: typing.Optional[typing.Union[str, int, float, bool]],
        traits: typing.Optional[typing.Dict[str, typing.Any]],
        metadata: typing.Optional[typing.Dict[str, typing.Any]],
    ) -> None:
        should_flush = False
        with self._lock:
            if event == FLAG_EXPOSURE_EVENT:
                # An exposure is defined by who saw which variant of which
                # feature; equal exposures within one flush interval add no
                # information, so only the first is buffered.
                exposure_key = ExposureKey(
                    feature_name=feature_name,
                    identifier=identifier,
                    value=str(value) if value is not None else None,
                )
                if exposure_key in self._buffered_exposure_keys:
                    logger.debug(
                        "Skipping duplicate %s event for feature %s, identifier %s",
                        FLAG_EXPOSURE_EVENT,
                        feature_name,
                        identifier,
                    )
                    return
                self._buffered_exposure_keys.add(exposure_key)
            self._buffer.append(
                {
                    "event": event,
                    "feature_name": feature_name,
                    "identifier": identifier,
                    "value": str(value) if value is not None else None,
                    "traits": dict(traits) if traits else None,
                    "metadata": {**(metadata or {}), "sdk_version": __version__},
                    "timestamp": int(datetime.now().timestamp() * 1000),
                }
            )
            if len(self._buffer) >= self._max_buffer:
                should_flush = True

        if should_flush:
            self.flush()

    def flush(self) -> None:
        with self._lock:
            if not self._buffer:
                return
            events = self._buffer
            self._buffer = []
            self._buffered_exposure_keys.clear()

        payload = json.dumps({"events": events})
        try:
            future = session.post(
                self._batch_endpoint,
                data=payload,
                timeout=3,
                headers={
                    "Content-Type": "application/json; charset=utf-8",
                    "X-Environment-Key": self._environment_key,
                    "Flagsmith-SDK-User-Agent": DEFAULT_USER_AGENT,
                },
            )
        except RuntimeError:
            logger.debug("Skipping flush: thread pool already shut down")
            return
        future.add_done_callback(lambda f: self._handle_flush_result(f, events))

    def _handle_flush_result(
        self,
        future: typing.Any,
        events: typing.List[typing.Dict[str, typing.Any]],
    ) -> None:
        try:
            response = future.result()
            response.raise_for_status()
        except Exception:
            logger.warning(
                "Failed to flush pipeline analytics, re-queuing events", exc_info=True
            )
            with self._lock:
                self._buffer = events + self._buffer
                self._buffer = self._buffer[: self._max_buffer]

    def start(self) -> None:
        self._schedule_flush()
        atexit.register(self.stop)

    def stop(self) -> None:
        atexit.unregister(self.stop)
        if self._timer is not None:
            self._timer.cancel()
        self.flush()

    def _schedule_flush(self) -> None:
        self._timer = threading.Timer(self._flush_interval_seconds, self._timer_flush)
        self._timer.daemon = True
        self._timer.start()

    def _timer_flush(self) -> None:
        self.flush()
        self._schedule_flush()
