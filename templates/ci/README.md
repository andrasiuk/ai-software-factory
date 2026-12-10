# CI templates

`python-stdlib.yml` is valid JSON-compatible YAML, with the same cost opt-in,
permissions, timeout and pinned checkout as central CI. The Python project
scaffold uses this baseline. Select project-specific commands/dependencies after
architecture approval; do not present this as universal application testing.

Before enabling `FACTORY_CI_ENABLED`, verify actual free allowance and no paid
overage per the central cost policy. An unset flag causes a skipped job, not a
successful validation. No Actions artifact/cache storage is used.

Checkout v7.0.1 commit was verified at:
https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1
