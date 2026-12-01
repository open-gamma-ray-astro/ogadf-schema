# ogadf-schema

Definition of the open gamma ray astronomy data formats using fits-schema

The existing EVENTS, GTI, and instrument response schemas accept
[GADF 0.2](https://gamma-astro-data-formats.readthedocs.io/en/v0.2/) and
[GADF 0.3](https://gamma-astro-data-formats.readthedocs.io/en/v0.3/).
Call `Schema.validate_hdu(hdu)` as usual. The validator uses each extension's
`HDUVERS` to apply the corresponding rules. Both `0.2` and `0.3` can have a `v`
prefix.

## Development

The package requires Python 3.12 or newer. Use uv to install the project and run
the same checks as CI.

```sh
uv sync --locked
uv run --locked pre-commit run --all-files
uv run --locked pytest test_versions.py
uv run --locked python test_fact_file.py
uv run --locked python test_magic_file.py
```

Run `uv run --locked pre-commit install` to run Ruff on staged files when committing.

Run `uv build` from a Git checkout with tags to build the distributions.
The package version comes from Git tags such as `v0.2.4.post1`. The minor version
tracks the newest GADF version supported at that release.

## WARNING

This is not the canonical source of this specification.
If you find disagreements between this package and the official specifications
at https://gamma-astro-data-formats.readthedocs.io/en/latest/index.html, please
open an issue here.
