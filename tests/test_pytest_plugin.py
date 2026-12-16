from unittest.mock import Mock, call

import pytest

from flagsmith.exceptions import FlagsmithFeatureDoesNotExistError
from flagsmith.models import Flag, Flags
from flagsmith.pytest_plugin import SetFlags, override_flagsmith


def test_named_overrides(flagsmith_set_flags: SetFlags) -> None:
    original = Flag(True, "original", 1, "checkout")
    other = Flag(True, "other", 2, "other")
    snapshot = Flags(flags={"checkout": original, "other": other})
    replacement = Flag(False, None, 1, "checkout")
    flagsmith_set_flags([replacement])

    assert snapshot.get_flag("checkout") is replacement
    assert not Flags().is_feature_enabled("checkout")
    assert snapshot.get_feature_value("checkout") is None
    assert snapshot.get_flag("other") is other

    with pytest.raises(RuntimeError):
        with override_flagsmith([original]):
            assert snapshot.get_flag("checkout") is original
            raise RuntimeError
    assert snapshot.get_flag("checkout") is replacement


def test_scope_restores_normal_lookup() -> None:
    flags = Flags()
    with override_flagsmith([Flag(True, 0, 1, "new")]):
        assert flags.get_feature_value("new") == 0
    with pytest.raises(FlagsmithFeatureDoesNotExistError):
        flags.get_flag("new")


def test_overrides_track_each_lookup_once(flagsmith_set_flags: SetFlags) -> None:
    analytics = Mock()
    other = Flag(True, "other", 2, "other")
    flags = Flags(flags={"other": other}, _analytics_processor=analytics)
    flagsmith_set_flags([Flag(False, None, 1, "checkout")])

    with override_flagsmith([Flag(True, "v2", 1, "checkout")]):
        assert flags.get_feature_value("checkout") == "v2"
        assert flags.get_flag("other") is other
    assert not flags.is_feature_enabled("checkout")

    assert analytics.track_feature.call_args_list == [
        call("checkout"),
        call("other"),
        call("checkout"),
    ]
