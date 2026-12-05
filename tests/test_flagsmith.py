import json
import logging
import threading
import time
import typing

import pytest
import requests
import responses
from flag_engine import engine
from pytest_mock import MockerFixture
from responses import matchers

from flagsmith import Flagsmith, __version__
from flagsmith.analytics import EventProcessorConfig
from flagsmith.api.types import EnvironmentModel
from flagsmith.exceptions import (
    FlagsmithAPIError,
    FlagsmithFeatureDoesNotExistError,
)
from flagsmith.local_evaluation import LocalEvaluation
from flagsmith.models import DefaultFlag, ExperimentMetadata, Flag, Flags
from flagsmith.offline_handlers import OfflineHandler
from flagsmith.types import SDKEvaluationContext


def test_flagsmith_starts_polling_manager_on_init_if_enabled(
    mocker: MockerFixture, server_api_key: str, requests_session_response_ok: None
) -> None:
    # Given
    mock_polling_manager = mocker.MagicMock()
    mocker.patch(
        "flagsmith.flagsmith.EnvironmentDataPollingManager",
        return_value=mock_polling_manager,
    )

    # When
    Flagsmith(environment_key=server_api_key, enable_local_evaluation=True)

    # Then
    mock_polling_manager.start.assert_called_once()


@responses.activate()
def test_update_environment_sets_environment(
    flagsmith: Flagsmith,
    environment_json: str,
    evaluation_context: SDKEvaluationContext,
) -> None:
    # Given
    responses.add(method="GET", url=flagsmith.environment_url, body=environment_json)
    assert flagsmith._local_evaluation is None

    # When
    flagsmith.update_environment()

    # Then
    assert flagsmith._local_evaluation is not None
    assert flagsmith._local_evaluation.context == (
        LocalEvaluation(evaluation_context).context
    )


@responses.activate()
def test_get_environment_flags_calls_api_when_no_local_environment(
    api_key: str, flagsmith: Flagsmith, flags_json: str
) -> None:
    # Given
    responses.add(method="GET", url=flagsmith.environment_flags_url, body=flags_json)

    # When
    all_flags = flagsmith.get_environment_flags().all_flags()

    # Then
    assert len(responses.calls) == 1
    assert responses.calls[0].request.headers["X-Environment-Key"] == api_key

    # Taken from hard coded values in tests/data/flags.json
    assert all_flags[0].enabled is True
    assert all_flags[0].value == "some-value"
    assert all_flags[0].feature_name == "some_feature"
    assert all_flags[0].reason == "DEFAULT"


@responses.activate()
def test_get_environment_flags_uses_local_environment_when_available(
    flagsmith: Flagsmith,
    evaluation_context: SDKEvaluationContext,
) -> None:
    # Given
    flagsmith._local_evaluation = LocalEvaluation(evaluation_context)
    flagsmith.enable_local_evaluation = True

    # When
    all_flags = flagsmith.get_environment_flags().all_flags()

    # Then
    assert len(responses.calls) == 0
    assert len(all_flags) == 1
    assert all_flags[0].feature_name == "some_feature"
    assert all_flags[0].enabled is True
    assert all_flags[0].value == "some-value"


def test_get_environment_flags__local_evaluation__omits_segments_needing_an_identity(
    mocker: MockerFixture,
    local_eval_flagsmith: Flagsmith,
    evaluation_context: SDKEvaluationContext,
) -> None:
    # Given
    mock_get_evaluation_result = mocker.patch(
        "flagsmith.flagsmith.engine.get_evaluation_result",
        autospec=True,
    )

    expected_evaluation_result = {
        "flags": {
            "some_feature": {
                "name": "some_feature",
                "enabled": True,
                "value": "some-feature-state-value",
                "reason": "DEFAULT",
                "metadata": {"id": 1},
            }
        },
        "segments": [],
    }

    mock_get_evaluation_result.return_value = expected_evaluation_result

    # When
    local_eval_flagsmith.get_environment_flags()

    # Then
    mock_get_evaluation_result.assert_called_once_with(
        context={**evaluation_context, "segments": {}},
    )


def test_get_environment_flags__local_evaluation__evaluates_once_per_environment(
    mocker: MockerFixture,
    local_eval_flagsmith: Flagsmith,
) -> None:
    # Given
    spy = mocker.spy(engine, "get_evaluation_result")

    # When
    first = local_eval_flagsmith.get_environment_flags()
    second = local_eval_flagsmith.get_environment_flags()

    # Then
    # the environment is evaluated once, each call getting its own mapping
    assert spy.call_count == 1
    assert first.flags == second.flags
    assert first.flags is not second.flags


def test_get_environment_flags__environment_refreshed__evaluates_again(
    mocker: MockerFixture,
    local_eval_flagsmith: Flagsmith,
    evaluation_context: SDKEvaluationContext,
) -> None:
    # Given
    local_eval_flagsmith.get_environment_flags()
    spy = mocker.spy(engine, "get_evaluation_result")

    # When
    local_eval_flagsmith._local_evaluation = LocalEvaluation(evaluation_context)
    local_eval_flagsmith.get_environment_flags()

    # Then
    spy.assert_called_once()


@responses.activate()
def test_get_identity_flags_calls_api_when_no_local_environment_no_traits(
    flagsmith: Flagsmith, identities_json: str
) -> None:
    # Given
    responses.add(method="POST", url=flagsmith.identities_url, body=identities_json)
    identifier = "identifier"

    # When
    identity_flags = flagsmith.get_identity_flags(identifier=identifier).all_flags()

    # Then
    body = responses.calls[0].request.body
    if isinstance(body, bytes):
        # Decode 'body' from bytes to string if it is in bytes format.
        body = body.decode()
    assert body == json.dumps({"identifier": identifier, "traits": []})

    # Taken from hard coded values in tests/data/identities.json
    assert identity_flags[0].enabled is True
    assert identity_flags[0].value == "some-value"
    assert identity_flags[0].feature_name == "some_feature"
    assert identity_flags[0].reason == "SPLIT; weight=50.0"


@responses.activate()
def test_get_identity_flags_calls_api_when_no_local_environment_with_traits(
    flagsmith: Flagsmith, identities_json: str
) -> None:
    # Given
    responses.add(method="POST", url=flagsmith.identities_url, body=identities_json)
    identifier = "identifier"
    traits = {"some_trait": "some_value"}

    # When
    identity_flags = flagsmith.get_identity_flags(identifier=identifier, traits=traits)

    # Then
    body = responses.calls[0].request.body
    if isinstance(body, bytes):
        # Decode 'body' from bytes to string if it is in bytes format.
        body = body.decode()
    assert body == json.dumps(
        {
            "identifier": identifier,
            "traits": [{"trait_key": k, "trait_value": v} for k, v in traits.items()],
        }
    )

    # Taken from hard coded values in tests/data/identities.json
    assert identity_flags.all_flags()[0].enabled is True
    assert identity_flags.all_flags()[0].value == "some-value"
    assert identity_flags.all_flags()[0].feature_name == "some_feature"


@responses.activate()
def test_get_identity_flags_uses_local_environment_when_available(
    flagsmith: Flagsmith,
    evaluation_context: SDKEvaluationContext,
    mocker: MockerFixture,
) -> None:
    # Given
    flagsmith._local_evaluation = LocalEvaluation(evaluation_context)
    flagsmith.enable_local_evaluation = True
    # `Flags` materialises identity flags via `engine.get_evaluation_result`
    # imported from `flagsmith.models`, so patch it where it's actually used.
    mock_get_evaluation_result = mocker.patch(
        "flagsmith.models.engine.get_evaluation_result",
        autospec=True,
    )

    expected_evaluation_result = {
        "flags": {
            "some_feature": {
                "name": "some_feature",
                "enabled": True,
                "value": "some-feature-state-value",
                "reason": "DEFAULT",
                "metadata": {"id": 1},
            }
        },
        "segments": [],
    }

    identifier = "identifier"
    traits = {"some_trait": "some_value"}

    mock_get_evaluation_result.return_value = expected_evaluation_result

    # When
    identity_flags = flagsmith.get_identity_flags(identifier, traits).all_flags()

    # Then
    mock_get_evaluation_result.assert_called_once()
    call_args = mock_get_evaluation_result.call_args
    context = call_args[0][0] if call_args.args else call_args[1]["context"]
    assert context["identity"]["identifier"] == identifier
    assert context["identity"]["traits"]["some_trait"] == "some_value"
    assert "some_trait" in context["identity"]["traits"]

    assert identity_flags[0].enabled is True
    assert identity_flags[0].value == "some-feature-state-value"


def test_get_identity_flags_includes_segments_in_evaluation_context(
    mocker: MockerFixture,
    local_eval_flagsmith: Flagsmith,
) -> None:
    # Given
    mock_get_evaluation_result = mocker.patch(
        "flagsmith.models.engine.get_evaluation_result",
        autospec=True,
    )

    expected_evaluation_result = {
        "flags": {
            "some_feature": {
                "name": "some_feature",
                "enabled": True,
                "value": "some-feature-state-value",
                "reason": "DEFAULT",
                "metadata": {"id": 1},
            }
        },
        "segments": [],
    }

    identifier = "identifier"
    traits = {"some_trait": "some_value"}

    mock_get_evaluation_result.return_value = expected_evaluation_result

    # When: `all_flags` triggers the bulk evaluation path on the lazy
    # `Flags` object, which is where the full identity context — segments
    # included — is passed to the engine.
    local_eval_flagsmith.get_identity_flags(identifier, traits).all_flags()

    # Then: segments are present in the context passed to the engine for
    # identity flags (in contrast to the env-flags path, which strips them).
    call_args = mock_get_evaluation_result.call_args
    context = call_args[0][0] if call_args.args else call_args[1]["context"]
    assert "segments" in context


def test_get_identity_flags__resolves_one_flag_at_a_time(
    local_eval_flagsmith: Flagsmith,
    mocker: MockerFixture,
) -> None:
    spy = mocker.spy(engine, "get_evaluation_result")

    # When: we ask for identity flags but never touch a specific flag...
    flags = local_eval_flagsmith.get_identity_flags("someone")

    # Then: nothing has been evaluated yet — no engine call, empty cache.
    assert spy.call_count == 0
    assert flags.flags == {}

    # And: touching one flag triggers exactly one engine call against a
    # *trimmed* context (the queried feature only), not the full env.
    flag = flags.get_flag("some_feature")
    assert isinstance(flag, Flag)
    assert flag.feature_name == "some_feature"
    assert set(flags.flags.keys()) == {"some_feature"}

    assert spy.call_count == 1
    trimmed_context = spy.call_args.kwargs.get("context") or spy.call_args.args[0]
    assert set(trimmed_context["features"]) == {"some_feature"}


def test_get_identity_flags__local_evaluation__dependent_flag_follows_prerequisite(
    flagsmith: Flagsmith,
    flag_dependency_context: SDKEvaluationContext,
) -> None:
    # Given
    flagsmith._local_evaluation = LocalEvaluation(flag_dependency_context)
    flagsmith.enable_local_evaluation = True

    # When
    identity_flags = flagsmith.get_identity_flags("user-1")

    # Then
    assert identity_flags.is_feature_enabled("dependent") is True
    assert identity_flags.get_feature_value("dependent") == "dependent-on"
    assert identity_flags.is_feature_enabled("transitive") is True


@responses.activate()
def test_get_identity_flags__transient_identity__calls_expected(
    flagsmith: Flagsmith,
    identities_json: str,
) -> None:
    # Given
    responses.add(
        method="POST",
        url=flagsmith.identities_url,
        body=identities_json,
        match=[
            matchers.json_params_matcher(
                {
                    "identifier": "identifier",
                    "traits": [
                        {"trait_key": "some_trait", "trait_value": "some_value"}
                    ],
                    "transient": True,
                }
            )
        ],
    )

    # When & Then
    flagsmith.get_identity_flags(
        "identifier",
        traits={"some_trait": "some_value"},
        transient=True,
    )


@responses.activate()
def test_get_identity_flags__transient_trait_keys__calls_expected(
    flagsmith: Flagsmith,
    identities_json: str,
    mocker: MockerFixture,
) -> None:
    # Given
    responses.add(
        method="POST",
        url=flagsmith.identities_url,
        body=identities_json,
        match=[
            matchers.json_params_matcher(
                {
                    "identifier": "identifier",
                    "traits": [
                        {
                            "trait_key": "some_trait",
                            "trait_value": "some_value",
                            "transient": True,
                        }
                    ],
                },
            )
        ],
    )

    # When & Then
    flagsmith.get_identity_flags(
        "identifier",
        traits={"some_trait": {"value": "some_value", "transient": True}},
    )


def test_request_connection_error_raises_flagsmith_api_error(
    mocker: MockerFixture, api_key: str
) -> None:
    """
    Test the behaviour when session.<method> raises a ConnectionError. Note that this
    does not account for the fact that we are using retries. Since this is a standard
    library, we leave this untested. It is assumed that, once the retries are exhausted,
    the requests library raises requests.ConnectionError.
    """

    # Given
    mock_session = mocker.MagicMock()
    mocker.patch("flagsmith.flagsmith.requests.Session", return_value=mock_session)

    flagsmith = Flagsmith(environment_key=api_key)

    mock_session.get.side_effect = requests.ConnectionError

    # When
    with pytest.raises(FlagsmithAPIError):
        flagsmith.get_environment_flags()

    # Then
    # expected exception raised


@responses.activate()
def test_non_200_response_raises_flagsmith_api_error(flagsmith: Flagsmith) -> None:
    # Given
    responses.add(url=flagsmith.environment_flags_url, method="GET", status=400)

    # When
    with pytest.raises(FlagsmithAPIError):
        flagsmith.get_environment_flags()

    # Then
    # expected exception raised


@pytest.mark.parametrize(
    "settings, expected_timeout",
    [
        ({"request_timeout_seconds": 5}, 5),  # Arbitrary timeout
        ({"request_timeout_seconds": None}, None),  # No timeout is forced
        ({}, 10),  # Default timeout
    ],
)
def test_request_times_out_according_to_setting(
    mocker: MockerFixture,
    api_key: str,
    settings: typing.Dict[str, typing.Any],
    expected_timeout: typing.Optional[int],
) -> None:
    # Given
    session = mocker.patch("flagsmith.flagsmith.requests.Session").return_value
    flagsmith = Flagsmith(
        environment_key=api_key,
        enable_local_evaluation=False,
        **settings,
    )

    # When
    flagsmith.get_environment_flags()

    # Then
    session.get.assert_called_once_with(
        "https://edge.api.flagsmith.com/api/v1/flags/",
        json=None,
        timeout=expected_timeout,
    )


@responses.activate()
def test_default_flag_is_used_when_no_environment_flags_returned(api_key: str) -> None:
    # Given
    feature_name = "some_feature"

    # a default flag and associated handler
    default_flag = DefaultFlag(True, "some-default-value")

    def default_flag_handler(feature_name: str) -> DefaultFlag:
        return default_flag

    flagsmith = Flagsmith(
        environment_key=api_key, default_flag_handler=default_flag_handler
    )

    # and we mock the API to return an empty list of flags
    responses.add(
        url=flagsmith.environment_flags_url, method="GET", body=json.dumps([])
    )

    # When
    flags = flagsmith.get_environment_flags()

    # Then
    # the data from the default flag is used
    flag = flags.get_flag(feature_name)
    assert flag.is_default
    assert flag.enabled == default_flag.enabled
    assert flag.value == default_flag.value


@responses.activate()
def test_default_flag_is_not_used_when_environment_flags_returned(
    api_key: str, flags_json: str
) -> None:
    # Given
    feature_name = "some_feature"

    # a default flag and associated handler
    default_flag = DefaultFlag(True, "some-default-value")

    def default_flag_handler(feature_name: str) -> DefaultFlag:
        return default_flag

    flagsmith = Flagsmith(
        environment_key=api_key, default_flag_handler=default_flag_handler
    )

    # but we mock the API to return an actual value for the same feature
    responses.add(url=flagsmith.environment_flags_url, method="GET", body=flags_json)

    # When
    flags = flagsmith.get_environment_flags()

    # Then
    # the data from the API response is used, not the default flag
    flag = flags.get_flag(feature_name)
    assert not flag.is_default
    assert flag.value != default_flag.value
    assert flag.value == "some-value"  # hard coded value in tests/data/flags.json


@responses.activate()
def test_default_flag_is_used_when_no_identity_flags_returned(api_key: str) -> None:
    # Given
    feature_name = "some_feature"

    # a default flag and associated handler
    default_flag = DefaultFlag(True, "some-default-value")

    def default_flag_handler(feature_name: str) -> DefaultFlag:
        return default_flag

    flagsmith = Flagsmith(
        environment_key=api_key, default_flag_handler=default_flag_handler
    )

    # and we mock the API to return an empty list of flags
    response_data: typing.Mapping[str, typing.Sequence[typing.Any]] = {
        "flags": [],
        "traits": [],
    }
    responses.add(
        url=flagsmith.identities_url, method="POST", body=json.dumps(response_data)
    )

    # When
    flags = flagsmith.get_identity_flags(identifier="identifier")

    # Then
    # the data from the default flag is used
    flag = flags.get_flag(feature_name)
    assert flag.is_default
    assert flag.enabled == default_flag.enabled
    assert flag.value == default_flag.value


@responses.activate()
def test_default_flag_is_not_used_when_identity_flags_returned(
    api_key: str, identities_json: str
) -> None:
    # Given
    feature_name = "some_feature"

    # a default flag and associated handler
    default_flag = DefaultFlag(True, "some-default-value")

    def default_flag_handler(feature_name: str) -> DefaultFlag:
        return default_flag

    flagsmith = Flagsmith(
        environment_key=api_key, default_flag_handler=default_flag_handler
    )

    # but we mock the API to return an actual value for the same feature
    responses.add(url=flagsmith.identities_url, method="POST", body=identities_json)

    # When
    flags = flagsmith.get_identity_flags(identifier="identifier")

    # Then
    # the data from the API response is used, not the default flag
    flag = flags.get_flag(feature_name)
    assert not flag.is_default
    assert flag.value != default_flag.value
    assert flag.value == "some-value"  # hard coded value in tests/data/identities.json


def test_default_flags_are_used_if_api_error_and_default_flag_handler_given(
    mocker: MockerFixture,
) -> None:
    # Given
    # a default flag and associated handler
    default_flag = DefaultFlag(True, "some-default-value")

    def default_flag_handler(feature_name: str) -> DefaultFlag:
        return default_flag

    # but we mock the request session to raise a ConnectionError
    mock_session = mocker.MagicMock()
    mocker.patch("flagsmith.flagsmith.requests.Session", return_value=mock_session)
    mock_session.get.side_effect = requests.ConnectionError

    flagsmith = Flagsmith(
        environment_key="some-key", default_flag_handler=default_flag_handler
    )

    # When
    flags = flagsmith.get_environment_flags()

    # Then
    assert flags.get_flag("some-feature") == default_flag


def test_get_identity_segments_no_traits(
    local_eval_flagsmith: Flagsmith,
) -> None:
    # Given
    identifier = "identifier"

    # When
    segments = local_eval_flagsmith.get_identity_segments(identifier)

    # Then
    assert segments == []


def test_get_identity_segments_with_valid_trait(
    local_eval_flagsmith: Flagsmith,
) -> None:
    # Given
    identifier = "identifier"
    traits = {"foo": "bar"}  # obtained from data/environment.json

    # When
    segments = local_eval_flagsmith.get_identity_segments(identifier, traits)

    # Then
    assert len(segments) == 1
    assert segments[0].name == "Test segment"  # obtained from data/environment.json


def test_get_identity_segments__identity_overrides__returns_expected(
    local_eval_flagsmith: Flagsmith,
) -> None:
    # Given
    # the identifier matches the identity override in data/environment.json
    identifier = "overridden-id"
    # traits match the "Test segment" segment in data/environment.json
    traits = {"foo": "bar"}

    # When
    segments = local_eval_flagsmith.get_identity_segments(identifier, traits)

    # Then
    # identity override virtual segment is not returned,
    # only the segment matching the traits
    assert len(segments) == 1
    assert segments[0].id == 1
    assert segments[0].name == "Test segment"


def test_get_identity_flags__local_evaluation_distinct_identity_overrides__returns_expected(
    local_eval_flagsmith: Flagsmith,
) -> None:
    # Given / When
    first_flag = local_eval_flagsmith.get_identity_flags("overridden-id").get_flag(
        "some_feature"
    )
    second_flag = local_eval_flagsmith.get_identity_flags(
        "another-overridden-id"
    ).get_flag("some_feature")

    # Then
    assert first_flag.value == "some-overridden-value"
    assert second_flag.value == "another-overridden-value"


def test_local_evaluation_requires_server_key() -> None:
    with pytest.raises(ValueError):
        Flagsmith(environment_key="not-a-server-key", enable_local_evaluation=True)


def test_initialise_flagsmith_with_proxies() -> None:
    # Given
    proxies = {"https": "https://my.proxy.com/proxy-me"}

    # When
    flagsmith = Flagsmith(environment_key="test-key", proxies=proxies)

    # Then
    assert flagsmith.session.proxies == proxies


def test_offline_mode(environment: EnvironmentModel) -> None:
    # Given
    class DummyOfflineHandler:
        def get_environment(self) -> EnvironmentModel:
            return environment

    # When
    flagsmith = Flagsmith(offline_mode=True, offline_handler=DummyOfflineHandler())

    # Then
    # we can request the flags from the client successfully
    environment_flags: Flags = flagsmith.get_environment_flags()
    assert environment_flags.is_feature_enabled("some_feature") is True

    identity_flags: Flags = flagsmith.get_identity_flags("identity")
    assert identity_flags.is_feature_enabled("some_feature") is True


@responses.activate()
def test_flagsmith_uses_offline_handler_if_set_and_no_api_response(
    mocker: MockerFixture,
    environment: EnvironmentModel,
) -> None:
    # Given
    api_url = "http://some.flagsmith.com/api/v1/"
    mock_offline_handler = mocker.MagicMock(spec=OfflineHandler)
    mock_offline_handler.get_environment.return_value = environment

    flagsmith = Flagsmith(
        environment_key="some-key",
        api_url=api_url,
        offline_handler=mock_offline_handler,
    )

    responses.get(flagsmith.environment_flags_url, status=500)
    responses.get(flagsmith.identities_url, status=500)

    # When
    environment_flags = flagsmith.get_environment_flags()
    identity_flags = flagsmith.get_identity_flags("identity", traits={})

    # Then
    mock_offline_handler.get_environment.assert_called_once_with()

    assert environment_flags.is_feature_enabled("some_feature") is True
    assert environment_flags.get_feature_value("some_feature") == "some-value"

    assert identity_flags.is_feature_enabled("some_feature") is True
    assert identity_flags.get_feature_value("some_feature") == "some-value"


@responses.activate()
def test_offline_mode__local_evaluation__correct_fallback(
    mocker: MockerFixture,
    environment: EnvironmentModel,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Given
    api_url = "http://some.flagsmith.com/api/v1/"
    mock_offline_handler = mocker.MagicMock(spec=OfflineHandler)
    mock_offline_handler.get_environment.return_value = environment

    mocker.patch("flagsmith.flagsmith.EnvironmentDataPollingManager")

    responses.get(api_url + "environment-document/", status=500)

    flagsmith = Flagsmith(
        environment_key="ser.some-key",
        api_url=api_url,
        enable_local_evaluation=True,
        offline_handler=mock_offline_handler,
    )

    # When
    environment_flags = flagsmith.get_environment_flags()
    identity_flags = flagsmith.get_identity_flags("identity", traits={})

    # Then
    mock_offline_handler.get_environment.assert_called_once_with()

    assert environment_flags.is_feature_enabled("some_feature") is True
    assert environment_flags.get_feature_value("some_feature") == "some-value"

    assert identity_flags.is_feature_enabled("some_feature") is True
    assert identity_flags.get_feature_value("some_feature") == "some-value"

    [error_log_record] = caplog.records
    assert error_log_record.levelname == "ERROR"
    assert error_log_record.message == "Error retrieving environment document from API"


def test_cannot_use_offline_mode_without_offline_handler() -> None:
    with pytest.raises(ValueError) as e:
        # When
        Flagsmith(offline_mode=True, offline_handler=None)

    # Then
    assert (
        e.exconly()
        == "ValueError: offline_handler must be provided to use offline mode."
    )


def test_cannot_use_default_handler_and_offline_handler(mocker: MockerFixture) -> None:
    # When
    with pytest.raises(ValueError) as e:
        Flagsmith(
            offline_handler=mocker.MagicMock(spec=OfflineHandler),
            default_flag_handler=lambda flag_name: DefaultFlag(
                enabled=True, value="foo"
            ),
        )

    # Then
    assert (
        e.exconly()
        == "ValueError: Cannot use both default_flag_handler and offline_handler."
    )


def test_cannot_create_flagsmith_client_in_remote_evaluation_without_api_key() -> None:
    # When
    with pytest.raises(ValueError) as e:
        Flagsmith()

    # Then
    assert e.exconly() == "ValueError: environment_key is required."


def test_stream_not_used_by_default(
    requests_session_response_ok: None, server_api_key: str
) -> None:
    # When
    flagsmith = Flagsmith(
        environment_key=server_api_key,
        enable_local_evaluation=True,
    )

    # Then
    assert hasattr(flagsmith, "event_stream_thread") is False


def test_stream_used_when_enable_realtime_updates_is_true(
    requests_session_response_ok: None, server_api_key: str, mocker: MockerFixture
) -> None:
    # Given
    mocker.patch(
        "flagsmith.streaming_manager.requests.get",
        side_effect=requests.exceptions.ReadTimeout(),
    )

    # When
    flagsmith = Flagsmith(
        environment_key=server_api_key,
        enable_local_evaluation=True,
        enable_realtime_updates=True,
    )

    # Then
    assert hasattr(flagsmith, "event_stream_thread") is True


def test_error_raised_when_realtime_updates_is_true_and_local_evaluation_false(
    requests_session_response_ok: None, server_api_key: str
) -> None:
    with pytest.raises(ValueError):
        Flagsmith(
            environment_key=server_api_key,
            enable_local_evaluation=False,
            enable_realtime_updates=True,
        )


@responses.activate()
def test_flagsmith_client_get_identity_flags__local_evaluation__returns_expected(
    environment_json: str,
    server_api_key: str,
) -> None:
    # Given
    identifier = "overridden-id"

    api_url = "https://mocked.flagsmith.com/api/v1/"
    environment_document_url = f"{api_url}environment-document/"
    responses.add(method="GET", url=environment_document_url, body=environment_json)

    flagsmith = Flagsmith(
        environment_key=server_api_key,
        api_url=api_url,
        enable_local_evaluation=True,
    )
    time.sleep(0.1)

    # When
    flag = flagsmith.get_identity_flags(identifier).get_flag("some_feature")

    # Then
    assert flag.enabled is False
    assert flag.value == "some-overridden-value"


def test_custom_feature_error_raised_when_invalid_feature(
    requests_session_response_ok: None, server_api_key: str
) -> None:
    # Given
    flagsmith = Flagsmith(
        environment_key=server_api_key,
        enable_local_evaluation=True,
    )

    flags = flagsmith.get_environment_flags()

    # Then
    with pytest.raises(FlagsmithFeatureDoesNotExistError):
        # When
        flags.is_feature_enabled("non-existing-feature")


@pytest.mark.parametrize(
    "kwargs,expected_headers",
    [
        (
            {
                "environment_key": "test-key",
                "application_metadata": {"name": "test-app", "version": "1.0.0"},
            },
            {
                "Flagsmith-Application-Name": "test-app",
                "Flagsmith-Application-Version": "1.0.0",
                "X-Environment-Key": "test-key",
            },
        ),
        (
            {
                "environment_key": "test-key",
                "application_metadata": {"name": "test-app"},
            },
            {
                "Flagsmith-Application-Name": "test-app",
                "X-Environment-Key": "test-key",
            },
        ),
        (
            {
                "environment_key": "test-key",
                "application_metadata": {"version": "1.0.0"},
            },
            {
                "Flagsmith-Application-Version": "1.0.0",
                "X-Environment-Key": "test-key",
            },
        ),
        (
            {
                "environment_key": "test-key",
                "application_metadata": {"version": "1.0.0"},
                "custom_headers": {"X-Custom-Header": "CustomValue"},
            },
            {
                "Flagsmith-Application-Version": "1.0.0",
                "X-Environment-Key": "test-key",
                "X-Custom-Header": "CustomValue",
            },
        ),
        (
            {
                "environment_key": "test-key",
                "application_metadata": None,
                "custom_headers": {"X-Custom-Header": "CustomValue"},
            },
            {
                "X-Environment-Key": "test-key",
                "X-Custom-Header": "CustomValue",
            },
        ),
        (
            {"environment_key": "test-key"},
            {
                "X-Environment-Key": "test-key",
            },
        ),
    ],
)
@responses.activate()
def test_flagsmith__init__expected_headers_sent(
    kwargs: typing.Dict[str, typing.Any],
    expected_headers: typing.Dict[str, str],
) -> None:
    # Given
    flagsmith = Flagsmith(**kwargs)
    responses.add(method="GET", url=flagsmith.environment_flags_url, body="{}")

    # When
    flagsmith.get_environment_flags()

    # Then
    headers = responses.calls[0].request.headers
    assert headers == {
        "User-Agent": f"flagsmith-python-sdk/{__version__}",
        "Accept-Encoding": "gzip, deflate",
        "Accept": "*/*",
        "Connection": "keep-alive",
        **expected_headers,
    }


def test_track_event_raises_without_config(api_key: str) -> None:
    flagsmith = Flagsmith(environment_key=api_key)
    with pytest.raises(ValueError, match="Events must be enabled"):
        flagsmith.track_event("purchase")


def test_track_event_rejects_reserved_prefix(api_key: str) -> None:
    flagsmith = Flagsmith(environment_key=api_key, enable_events=True)
    with pytest.raises(ValueError, match='reserved "\\$" prefix'):
        flagsmith.track_event("$made_up")


def test_event_processor_config_without_enable_events_raises(api_key: str) -> None:
    config = EventProcessorConfig(events_api_url="http://test/")
    with pytest.raises(
        ValueError,
        match="event_processor_config can only be set when enable_events=True",
    ):
        Flagsmith(environment_key=api_key, event_processor_config=config)


def test_enable_events_without_config_uses_default(api_key: str) -> None:
    flagsmith = Flagsmith(environment_key=api_key, enable_events=True)
    assert flagsmith._event_processor is not None
    assert (
        flagsmith._event_processor._batch_endpoint
        == "https://events.api.flagsmith.com/v1/events"
    )


def test_track_event_delegates_to_event_processor(
    mocker: MockerFixture, api_key: str
) -> None:
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )

    mock_track = mocker.patch.object(flagsmith._event_processor, "track_event")

    flagsmith.track_event(
        "purchase",
        identifier="user1",
        value=99.5,
        traits={"plan": {"value": "premium", "transient": True}},
        metadata={"amount": 99},
    )

    mock_track.assert_called_once_with(
        event="purchase",
        identifier="user1",
        value=99.5,
        traits={"plan": "premium"},
        metadata={"amount": 99},
    )


def test_flush_events__events_tracked__sent_to_events_api(
    api_key: str, mocked_responses: responses.RequestsMock
) -> None:
    # Given
    flagsmith = Flagsmith(
        environment_key=api_key,
        enable_events=True,
        event_processor_config=EventProcessorConfig(events_api_url="http://test/"),
    )
    mocked_responses.post("http://test/v1/events", status=202)
    flagsmith.track_event("purchase", identifier="user1")

    # When
    flagsmith.flush_events()

    # Then
    assert len(mocked_responses.calls) == 1
    request_body = mocked_responses.calls[0].request.body
    assert request_body
    body = json.loads(request_body)
    assert [e["event"] for e in body["events"]] == ["purchase"]


def test_flush_events__events_disabled__does_nothing(
    api_key: str, caplog: pytest.LogCaptureFixture
) -> None:
    # Given
    flagsmith = Flagsmith(environment_key=api_key)

    # When
    flagsmith.flush_events()

    # Then
    assert caplog.messages == ["Not flushing events: events are not enabled."]


def test_close__events_tracked__sent_within_timeout(
    mocker: MockerFixture, api_key: str
) -> None:
    # Given
    flagsmith = Flagsmith(environment_key=api_key, enable_events=True)
    assert flagsmith._event_processor
    mock_close = mocker.patch.object(flagsmith._event_processor, "close")

    # When
    flagsmith.close(timeout_seconds=2)

    # Then
    mock_close.assert_called_once_with(2)


def test_del__events_tracked__stops_event_processor_without_waiting(
    mocker: MockerFixture, api_key: str
) -> None:
    # Given
    flagsmith = Flagsmith(environment_key=api_key, enable_events=True)
    assert flagsmith._event_processor
    mock_stop = mocker.patch.object(flagsmith._event_processor, "stop")
    mock_close = mocker.patch.object(flagsmith._event_processor, "close")

    # When
    flagsmith.__del__()

    # Then
    mock_stop.assert_called_once_with()
    mock_close.assert_not_called()


def test_close__local_evaluation__stops_polling(
    mocker: MockerFixture,
    local_eval_flagsmith: Flagsmith,
) -> None:
    # Given
    mock_stop = mocker.patch.object(
        local_eval_flagsmith.environment_data_polling_manager_thread, "stop"
    )

    # When
    local_eval_flagsmith.close()

    # Then
    mock_stop.assert_called_once_with()


def test_close__realtime_updates__stops_streaming(
    requests_session_response_ok: None, server_api_key: str, mocker: MockerFixture
) -> None:
    # Given
    mocker.patch(
        "flagsmith.streaming_manager.requests.get",
        side_effect=requests.exceptions.ReadTimeout(),
    )
    flagsmith = Flagsmith(
        environment_key=server_api_key,
        enable_local_evaluation=True,
        enable_realtime_updates=True,
    )
    mock_stop = mocker.patch.object(flagsmith.event_stream_thread, "stop")

    # When
    flagsmith.close()

    # Then
    mock_stop.assert_called_once_with()


def test_track_exposure_event_raises_without_config(api_key: str) -> None:
    flagsmith = Flagsmith(environment_key=api_key)
    with pytest.raises(ValueError, match="Events must be enabled"):
        flagsmith.track_exposure_event("checkout_v2")


def test_track_exposure_event__no_identifier__exposure_not_sent(
    mocker: MockerFixture,
    api_key: str,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Given
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )

    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")

    # When
    flagsmith.track_exposure_event("checkout_v2", value="variant_b")

    # Then
    mock_track.assert_not_called()
    assert "an exposure requires an identifier" in caplog.text


def test_track_exposure_event_delegates_to_event_processor(
    mocker: MockerFixture, api_key: str
) -> None:
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )

    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")

    flagsmith.track_exposure_event(
        "checkout_v2",
        identifier="user1",
        value="variant_b",
        traits={"plan": {"value": "premium", "transient": True}},
        metadata={"source": "homepage"},
    )

    mock_track.assert_called_once_with(
        feature_name="checkout_v2",
        identifier="user1",
        value="variant_b",
        traits={"plan": "premium"},
        metadata={"source": "homepage"},
    )


def test_get_experiment_flag_raises_without_events_enabled(api_key: str) -> None:
    flagsmith = Flagsmith(environment_key=api_key)
    with pytest.raises(ValueError, match="Events must be enabled"):
        flagsmith.get_experiment_flag(feature_name="some_feature", identifier="user1")


@responses.activate()
def test_get_experiment_flag__variant__returns_flag_and_tracks_exposure(
    mocker: MockerFixture, api_key: str, identities_json: str
) -> None:
    # Given
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )

    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")
    responses.add(method="POST", url=flagsmith.identities_url, body=identities_json)

    # When
    result = flagsmith.get_experiment_flag(
        feature_name="some_feature",
        identifier="user1",
        traits={"plan": "premium"},
    )

    # Then
    assert isinstance(result, Flag)
    assert result.is_default is False
    assert result.feature_name == "some_feature"
    assert result.value == "some-value"
    assert result.variant == "treatment"
    # Taken from hard coded values in tests/data/identities.json
    assert result.experiment == ExperimentMetadata(
        id=42,
        name="Some experiment",
        in_experiment=True,
    )
    mock_track.assert_called_once_with(
        feature_name="some_feature",
        identifier="user1",
        value="treatment",
        traits={"plan": "premium"},
        metadata={"experiment_id": 42},
    )


@responses.activate()
def test_get_experiment_flag__default_flag__skips_exposure(
    mocker: MockerFixture, api_key: str, caplog: pytest.LogCaptureFixture
) -> None:
    # Given
    config = EventProcessorConfig(events_api_url="http://test/")

    def default_flag_handler(feature_name: str) -> DefaultFlag:
        return DefaultFlag(enabled=True, value="default-variant")

    flagsmith = Flagsmith(
        environment_key=api_key,
        enable_events=True,
        event_processor_config=config,
        default_flag_handler=default_flag_handler,
    )
    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")
    responses.add(
        method="POST",
        url=flagsmith.identities_url,
        body=json.dumps({"flags": [], "traits": []}),
    )

    # When
    with caplog.at_level(logging.DEBUG, logger="flagsmith.flagsmith"):
        result = flagsmith.get_experiment_flag(
            feature_name="missing_feature", identifier="user1"
        )

    # Then
    assert isinstance(result, DefaultFlag)
    assert result.is_default is True
    assert result.value == "default-variant"
    mock_track.assert_not_called()
    assert (
        "Not sending $flag_exposure for feature missing_feature: feature not found."
        in caplog.messages
    )


def test_get_experiment_flag__variant__used_as_exposure_value(
    mocker: MockerFixture, api_key: str
) -> None:
    # Given
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )
    flag = Flag(
        enabled=True,
        value="blue",
        feature_name="checkout_v2",
        feature_id=1,
        variant="control",
        experiment=ExperimentMetadata(
            id=42,
            name="New checkout CTA",
            in_experiment=True,
        ),
    )
    mocker.patch.object(
        flagsmith,
        "get_identity_flags",
        return_value=Flags(flags={"checkout_v2": flag}),
    )
    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")

    # When
    flagsmith.get_experiment_flag(feature_name="checkout_v2", identifier="user1")

    # Then
    mock_track.assert_called_once_with(
        feature_name="checkout_v2",
        identifier="user1",
        value="control",
        traits=None,
        metadata={"experiment_id": 42},
    )


@pytest.mark.parametrize(
    "experiment",
    [
        pytest.param(None, id="no-experiment"),
        pytest.param(
            ExperimentMetadata(id=42, name="New checkout CTA", in_experiment=False),
            id="not-enrolled",
        ),
    ],
)
def test_get_experiment_flag__not_in_experiment__skips_exposure(
    mocker: MockerFixture,
    api_key: str,
    caplog: pytest.LogCaptureFixture,
    experiment: typing.Optional[ExperimentMetadata],
) -> None:
    # Given
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )
    flag = Flag(
        enabled=True,
        value="blue",
        feature_name="checkout_v2",
        feature_id=1,
        variant="control",
        experiment=experiment,
    )
    mocker.patch.object(
        flagsmith,
        "get_identity_flags",
        return_value=Flags(flags={"checkout_v2": flag}),
    )
    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")

    # When
    with caplog.at_level(logging.DEBUG, logger="flagsmith.flagsmith"):
        result = flagsmith.get_experiment_flag(
            feature_name="checkout_v2", identifier="user1"
        )

    # Then
    assert result is flag
    mock_track.assert_not_called()
    assert (
        "Not sending $flag_exposure for feature checkout_v2:"
        " identity is not in a running experiment." in caplog.messages
    )


def test_get_experiment_flag__in_experiment_without_variant__skips_exposure(
    mocker: MockerFixture, api_key: str, caplog: pytest.LogCaptureFixture
) -> None:
    # Given
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )
    flag = Flag(
        enabled=True,
        value="blue",
        feature_name="checkout_v2",
        feature_id=1,
        variant=None,
        experiment=ExperimentMetadata(
            id=42, name="New checkout CTA", in_experiment=True
        ),
    )
    mocker.patch.object(
        flagsmith,
        "get_identity_flags",
        return_value=Flags(flags={"checkout_v2": flag}),
    )
    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")

    # When
    with caplog.at_level(logging.DEBUG, logger="flagsmith.flagsmith"):
        result = flagsmith.get_experiment_flag(
            feature_name="checkout_v2", identifier="user1"
        )

    # Then
    assert result is flag
    mock_track.assert_not_called()
    assert (
        "Not sending $flag_exposure for feature checkout_v2: flag has no variant."
        in caplog.messages
    )


@responses.activate()
def test_flagsmith_posts_analytics_to_analytics_url_when_set(
    api_key: str, flags_json: str, mocker: MockerFixture
) -> None:
    # Given
    mocker.patch("flagsmith.analytics.session", requests.Session())
    flagsmith = Flagsmith(
        environment_key=api_key,
        api_url="http://edge-proxy.internal/api/v1/",
        analytics_url="http://core-api.flagsmith.com/api/v1/analytics/flags",
        enable_analytics=True,
    )

    expected_analytics_url = "http://core-api.flagsmith.com/api/v1/analytics/flags/"
    responses.add(method="GET", url=flagsmith.environment_flags_url, body=flags_json)
    responses.add(method="POST", url=expected_analytics_url, status=200)

    # When
    flags = flagsmith.get_environment_flags()
    assert flags.is_feature_enabled("some_feature") is True
    assert flagsmith._analytics_processor is not None
    flagsmith._analytics_processor.flush()

    # Then
    analytics_posts = [
        call
        for call in responses.calls
        if call.request.method == "POST" and call.request.url == expected_analytics_url
    ]
    assert len(analytics_posts) == 1
    request = analytics_posts[0].request
    assert request.body is not None
    assert json.loads(request.body) == {"some_feature": 1}
    assert request.headers["X-Environment-Key"] == api_key
    assert not [
        call
        for call in responses.calls
        if call.request.method == "POST"
        and call.request.url
        and "edge-proxy" in call.request.url
    ]


@responses.activate()
def test_flagsmith_posts_analytics_to_api_url_when_analytics_url_unset(
    api_key: str, flags_json: str, mocker: MockerFixture
) -> None:
    # Given
    mocker.patch("flagsmith.analytics.session", requests.Session())
    flagsmith = Flagsmith(
        environment_key=api_key,
        api_url="http://core-api.flagsmith.com/api/v1/",
        enable_analytics=True,
    )

    expected_analytics_url = "http://core-api.flagsmith.com/api/v1/analytics/flags/"
    responses.add(method="GET", url=flagsmith.environment_flags_url, body=flags_json)
    responses.add(method="POST", url=expected_analytics_url, status=200)

    # When
    flags = flagsmith.get_environment_flags()
    assert flags.is_feature_enabled("some_feature") is True
    assert flagsmith._analytics_processor is not None
    flagsmith._analytics_processor.flush()

    # Then
    analytics_posts = [
        call
        for call in responses.calls
        if call.request.method == "POST" and call.request.url == expected_analytics_url
    ]
    assert len(analytics_posts) == 1


def test_get_experiment_flag__disabled_feature__skips_exposure(
    mocker: MockerFixture, api_key: str, caplog: pytest.LogCaptureFixture
) -> None:
    # Given
    config = EventProcessorConfig(events_api_url="http://test/")
    flagsmith = Flagsmith(
        environment_key=api_key, enable_events=True, event_processor_config=config
    )
    flag = Flag(
        enabled=False,
        value="blue",
        feature_name="checkout_v2",
        feature_id=1,
        variant="control",
    )
    mocker.patch.object(
        flagsmith,
        "get_identity_flags",
        return_value=Flags(flags={"checkout_v2": flag}),
    )
    mock_track = mocker.patch.object(flagsmith._event_processor, "track_exposure_event")

    # When
    with caplog.at_level(logging.DEBUG, logger="flagsmith.flagsmith"):
        result = flagsmith.get_experiment_flag(
            feature_name="checkout_v2", identifier="user1"
        )

    # Then
    assert result is flag
    mock_track.assert_not_called()
    assert (
        "Not sending $flag_exposure for feature checkout_v2: feature is disabled."
        in caplog.messages
    )


def test_get_experiment_flag__local_evaluation__enrolled__tracks_exposure(
    mocker: MockerFixture, local_experiment_flagsmith: Flagsmith
) -> None:
    # Given
    assert local_experiment_flagsmith._event_processor
    mock_track = mocker.patch.object(
        local_experiment_flagsmith._event_processor, "track_exposure_event"
    )

    # When
    flag = local_experiment_flagsmith.get_experiment_flag(
        feature_name="checkout", identifier="user_123", traits={"plan": "premium"}
    )

    # Then
    assert isinstance(flag, Flag)
    assert flag.value == "hello treatment"
    assert flag.variant == "treatment"
    assert flag.experiment == ExperimentMetadata(
        id=42, name="Checkout experiment", in_experiment=True
    )
    mock_track.assert_called_once_with(
        feature_name="checkout",
        identifier="user_123",
        value="treatment",
        traits={"plan": "premium"},
        metadata={"experiment_id": 42},
    )


@pytest.mark.parametrize(
    "feature_name, identifier, traits, expected_value, expected_experiment",
    [
        pytest.param(
            "checkout",
            "user_123",
            {"plan": "free"},
            "control",
            ExperimentMetadata(id=42, name="Checkout experiment", in_experiment=False),
            id="not-enrolled",
        ),
        pytest.param(
            "checkout",
            "user_overridden",
            {"plan": "premium"},
            "hello override",
            None,
            id="identity-override",
        ),
        pytest.param(
            "plain",
            "user_123",
            {"plan": "premium"},
            "hello",
            None,
            id="no-experiment",
        ),
    ],
)
def test_get_experiment_flag__local_evaluation__not_enrolled__skips_exposure(
    mocker: MockerFixture,
    local_experiment_flagsmith: Flagsmith,
    feature_name: str,
    identifier: str,
    traits: typing.Dict[str, typing.Any],
    expected_value: str,
    expected_experiment: typing.Optional[ExperimentMetadata],
) -> None:
    # Given
    assert local_experiment_flagsmith._event_processor
    mock_track = mocker.patch.object(
        local_experiment_flagsmith._event_processor, "track_exposure_event"
    )

    # When
    flag = local_experiment_flagsmith.get_experiment_flag(
        feature_name=feature_name, identifier=identifier, traits=traits
    )

    # Then
    assert isinstance(flag, Flag)
    assert flag.value == expected_value
    assert flag.experiment == expected_experiment
    mock_track.assert_not_called()


def test_get_environment_flags__local_evaluation__running_experiment__no_experiment(
    local_experiment_flagsmith: Flagsmith,
) -> None:
    # When
    flag = local_experiment_flagsmith.get_environment_flags().get_flag("checkout")

    # Then - as with remote evaluation, only an identity is enrolled in one
    assert isinstance(flag, Flag)
    assert flag.value == "control"
    assert flag.experiment is None


def test_flagsmith__proxies__used_by_realtime_analytics_and_events(
    requests_session_response_ok: None,
    server_api_key: str,
    mocker: MockerFixture,
) -> None:
    # Given
    proxies = {"https": "http://proxy.example.com:3128"}
    request_started = threading.Event()

    def get_stream(*args: typing.Any, **kwargs: typing.Any) -> typing.NoReturn:
        request_started.set()
        raise requests.exceptions.ReadTimeout()

    mock_get = mocker.patch(
        "flagsmith.streaming_manager.requests.get", side_effect=get_stream
    )
    mock_session = mocker.patch("flagsmith.analytics.session")
    mock_events = mocker.patch("flagsmith.flagsmith.EventProcessor")

    # When
    flagsmith = Flagsmith(
        environment_key=server_api_key,
        enable_local_evaluation=True,
        enable_realtime_updates=True,
        enable_analytics=True,
        enable_events=True,
        proxies=proxies,
    )
    try:
        assert request_started.wait(timeout=5), "SSE request did not start"
    finally:
        flagsmith.event_stream_thread.stop()
        flagsmith.event_stream_thread.join(timeout=5)
    assert flagsmith._analytics_processor
    flagsmith._analytics_processor.track_feature("my_feature")
    flagsmith._analytics_processor.flush()

    # Then
    assert mock_get.call_args.kwargs["proxies"] == proxies
    assert mock_session.post.call_args.kwargs["proxies"] == proxies
    assert mock_events.call_args.kwargs["proxies"] == proxies
