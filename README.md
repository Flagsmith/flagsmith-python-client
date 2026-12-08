# Flagsmith Python SDK

> Flagsmith allows you to manage feature flags and remote config across multiple projects, environments and
> organisations.

The SDK for Python applications for [https://www.flagsmith.com/](https://www.flagsmith.com/).

## Adding to your project

For full documentation visit
[https://docs.flagsmith.com/clients/server-side?language=python](https://docs.flagsmith.com/clients/server-side?language=python).

## Default identity traits

Set `global_traits` when constructing the client to reuse application-wide traits, such as an app name or developer
branch:

```python
from flagsmith import Flagsmith

flagsmith = Flagsmith(
    environment_key="<your API key>",
    global_traits={
        "app": "orders",
        "branch": {"value": "main", "transient": True},
    },
)
flags = flagsmith.get_identity_flags("user-123", {"num_orders": 10})
# Override one default for this call without changing future evaluations.
preview = flagsmith.get_identity_flags("user-123", {"branch": "feature-checkout"})
```

The client copies the defaults at initialization. Per-call traits override matching keys, including `None`, `False`, `0`
and empty strings. `None` retains its usual remote meaning of removing a persisted trait; it does not fall back to the
global value for that call. Subsequent calls use the defaults again.

Defaults apply to remote, local and offline identity evaluation, identity segment lookups and experiment evaluations.
They are also included in custom and exposure events. Environment-only flags are unchanged. Remote evaluations persist
default traits just like per-call traits unless the identity or trait is marked transient; local and offline evaluation
do not persist traits.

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
