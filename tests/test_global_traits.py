import json
import typing
from copy import deepcopy

import pytest
import responses
from pytest_mock import MockerFixture

from flagsmith import EventProcessorConfig, Flagsmith
from flagsmith.api.types import EnvironmentModel
from flagsmith.local_evaluation import LocalEvaluation
from flagsmith.models import ExperimentMetadata, Flag, Flags
from flagsmith.types import SDKEvaluationContext, TraitConfig


@pytest.mark.parametrize("value", ["feature-branch", "", 0, False, None])
@responses.activate()
def test_global_traits_remote_overrides_preserve_falsy_values(
    api_key: str, identities_json: str, value: typing.Any
) -> None:
    # Given
    client = Flagsmith(
        environment_key=api_key,
        global_traits={"app": "orders", "branch": "main"},
    )
    responses.add("POST", client.identities_url, body=identities_json)
    per_call = {"branch": value}

    # When
    client.get_identity_flags("user-1", per_call)

    # Then
    body = responses.calls[0].request.body
    assert isinstance(body, (str, bytes))
    assert json.loads(body) == {
        "identifier": "user-1",
        "traits": [
            {"trait_key": "app", "trait_value": "orders"},
            {"trait_key": "branch", "trait_value": value},
        ],
    }
    assert per_call == {"branch": value}


@responses.activate()
def test_global_traits_are_snapshotted_and_reused_without_call_leakage(
    api_key: str, identities_json: str
) -> None:
    # Given
    branch: TraitConfig = {"value": "main", "transient": True}
    global_traits = {"branch": branch}
    client = Flagsmith(environment_key=api_key, global_traits=global_traits)
    branch["value"] = "changed-after-init"
    global_traits.clear()
    responses.add("POST", client.identities_url, body=identities_json)

    # When
    client.get_identity_flags("first", {"branch": "temporary"})
    client.get_identity_flags("second", transient=True)
    client.get_identity_flags("third", {})

    # Then
    payloads = []
    for call in responses.calls:
        body = call.request.body
        assert isinstance(body, (str, bytes))
        payloads.append(json.loads(body))
    assert payloads[0]["traits"] == [
        {"trait_key": "branch", "trait_value": "temporary"}
    ]
    expected = [{"trait_key": "branch", "trait_value": "main", "transient": True}]
    assert payloads[1] == {
        "identifier": "second",
        "traits": expected,
        "transient": True,
    }
    assert payloads[2] == {"identifier": "third", "traits": expected}


@pytest.mark.parametrize("offline", [False, True])
def test_global_traits_drive_local_and_offline_flags_and_segments(
    api_key: str,
    evaluation_context: SDKEvaluationContext,
    environment: EnvironmentModel,
    mocker: MockerFixture,
    offline: bool,
) -> None:
    # Given
    # Use the real evaluator: foo=bar matches the fixture's segment.
    unchanged_context = deepcopy(evaluation_context)
    context = deepcopy(evaluation_context)
    assert context["segments"] is not None
    context["segments"]["1"]["overrides"] = [
        {
            "key": "1",
            "name": "some_feature",
            "enabled": False,
            "value": "global-match",
            "metadata": {"id": 1},
        }
    ]
    handler = mocker.Mock()
    handler.get_environment.return_value = environment
    client = Flagsmith(
        environment_key=api_key,
        offline_mode=offline,
        offline_handler=handler if offline else None,
        global_traits={"foo": {"value": "bar", "transient": True}},
    )
    client._local_evaluation = LocalEvaluation(context)
    client.enable_local_evaluation = not offline

    # When
    default_value = client.get_identity_flags("user-1").get_feature_value(
        "some_feature"
    )
    default_segments = client.get_identity_segments("user-1")
    override_value = client.get_identity_flags(
        "user-2", {"foo": "other"}
    ).get_feature_value("some_feature")
    override_segments = client.get_identity_segments("user-2", {"foo": "other"})
    cleared_segments = client.get_identity_segments("user-3", {"foo": None})
    later_value = client.get_identity_flags("user-4").get_feature_value("some_feature")
    environment_value = client.get_environment_flags().get_feature_value("some_feature")

    # Then
    assert default_value == "global-match"
    assert [segment.name for segment in default_segments] == ["Test segment"]
    assert override_value == "some-value"
    assert override_segments == []
    assert cleared_segments == []
    assert later_value == "global-match"
    assert environment_value == "some-value"
    assert evaluation_context == unchanged_context


def test_global_traits_are_used_in_experiment_exposures_and_custom_events(
    api_key: str, mocker: MockerFixture
) -> None:
    # Given
    client = Flagsmith(
        environment_key=api_key,
        enable_events=True,
        event_processor_config=EventProcessorConfig(events_api_url="http://test/"),
        global_traits={"app": "orders", "branch": {"value": "main", "transient": True}},
    )
    flag = Flag(
        enabled=True,
        value="blue",
        feature_name="checkout",
        feature_id=1,
        variant="control",
        experiment=ExperimentMetadata(id=42, name="Checkout", in_experiment=True),
    )
    evaluate = mocker.patch.object(
        client,
        "_get_identity_flags_from_api",
        return_value=Flags(flags={"checkout": flag}),
    )
    exposure = mocker.patch.object(client._event_processor, "track_exposure_event")
    custom = mocker.patch.object(client._event_processor, "track_event")

    # When
    client.get_experiment_flag("checkout", "user-1", {"branch": "feature"})
    # Then
    evaluate.assert_called_once_with(
        "user-1", {"app": "orders", "branch": "feature"}, transient=False
    )
    exposure.assert_called_once_with(
        feature_name="checkout",
        identifier="user-1",
        value="control",
        traits={"app": "orders", "branch": "feature"},
        metadata={"experiment_id": 42},
    )
    # When
    client.track_event("purchase", "user-1", traits={"branch": "feature"})
    # Then
    assert custom.call_args.kwargs["traits"] == {"app": "orders", "branch": "feature"}

    # Given
    exposure.reset_mock()
    # When
    client.track_exposure_event("checkout", "user-2")
    # Then
    assert exposure.call_args.kwargs["traits"] == {"app": "orders", "branch": "main"}
