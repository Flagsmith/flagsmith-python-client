"""Flag overrides for applications testing with pytest."""

from contextlib import ExitStack, contextmanager
from typing import Callable, Iterable, Iterator, Union
from unittest.mock import patch

import pytest

from flagsmith.models import DefaultFlag, Flag, Flags

SetFlags = Callable[[Iterable[Flag]], None]


@contextmanager
def override_flagsmith(flags: Iterable[Flag]) -> Iterator[None]:
    """Override named flag lookups for the duration of the context."""
    overrides = {flag.feature_name: flag for flag in flags}
    original = Flags.get_flag

    def get_flag(self: Flags, feature_name: str) -> Union[DefaultFlag, Flag]:
        if feature_name in overrides:
            if self._analytics_processor:
                self._analytics_processor.track_feature(feature_name)
            return overrides[feature_name]
        return original(self, feature_name)

    with patch.object(Flags, "get_flag", get_flag):
        yield


@pytest.fixture
def flagsmith_set_flags() -> Iterator[SetFlags]:
    """Override named flags until the end of the test."""
    with ExitStack() as stack:

        def set_flags(flags: Iterable[Flag]) -> None:
            stack.enter_context(override_flagsmith(flags))

        yield set_flags
