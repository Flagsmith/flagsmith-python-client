# Flagsmith Python SDK

> Flagsmith allows you to manage feature flags and remote config across multiple projects, environments and
> organisations.

The SDK for Python applications for [https://www.flagsmith.com/](https://www.flagsmith.com/).

## Adding to your project

For full documentation visit
[https://docs.flagsmith.com/clients/server-side?language=python](https://docs.flagsmith.com/clients/server-side?language=python).

## Overriding flags in pytest

Use the `flagsmith_set_flags` fixture to override named flag lookups on any `Flags` instance for the rest of a test.
Other flags use normal SDK evaluation.

```python
from flagsmith.models import Flag, Flags
from flagsmith.pytest_plugin import SetFlags, override_flagsmith


def test_checkout(flagsmith_set_flags: SetFlags) -> None:
    flags = Flags()
    flagsmith_set_flags([Flag(True, "v2", 1, "new_checkout")])
    assert flags.is_feature_enabled("new_checkout")

    with override_flagsmith([Flag(False, None, 1, "new_checkout")]):
        assert not flags.is_feature_enabled("new_checkout")

    assert flags.is_feature_enabled("new_checkout")
```

Use `override_flagsmith` for a shorter override. Leaving the block restores the
previous values.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct, and the process for submitting pull
requests

## Getting Help

If you encounter a bug or feature request we would like to hear about it. Before you submit an issue please search
existing issues in order to prevent duplicates.

## Get in touch

If you have any questions about our projects you can email
<a href="mailto:support@flagsmith.com">support@flagsmith.com</a>.

## Useful links

[Website](https://www.flagsmith.com/)

[Documentation](https://docs.flagsmith.com/)
