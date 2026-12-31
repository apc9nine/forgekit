# Publishing to PyPI

The three tools ship as installable packages. Distribution names use the
`forgekit-*` namespace (the bare `pdfforge` name was already taken on PyPI by
an unrelated project), but the **console commands stay the same**:
`pdfforge`, `tidyfold`, `pixsqueeze`.

| Package (PyPI) | Command you type | Deps |
|----------------|------------------|------|
| `forgekit-pdfforge` | `pdfforge` | pypdf, Pillow, PyMuPDF |
| `forgekit-tidyfold` | `tidyfold` | none |
| `forgekit-pixsqueeze` | `pixsqueeze` | Pillow |

## One-time setup

```bash
python -m pip install --upgrade pip build twine
```

## Build each package

```bash
cd tools/pdfforge
python -m build
# -> dist/forgekit_pdfforge-1.0.0-py3-none-any.whl
# -> dist/forgekit_pdfforge-1.0.0.tar.gz

cd ../tidyfold
python -m build

cd ../pixsqueeze
python -m build
```

## Upload

First create an API token at https://pypi.org/manage/account/token/ (scope:
the single project). Then:

```bash
# one-time: store your token
python -m twine upload --repository pypi dist/*   # prompts for username __token__ + token
```

Or use `keyring`/`.pypirc`. Simplest reliable path:

```bash
cd tools/pdfforge
python -m twine upload dist/*
```

Repeat for `tidyfold` and `pixsqueeze`.

## Verify

```bash
pip install forgekit-pdfforge
pdfforge --help          # should print the PDFForge help

pip install forgekit-tidyfold
tidyfold --help

pip install forgekit-pixsqueeze
pixsqueeze --help
```

## Local smoke check before uploading (recommended)

```bash
cd tools/pdfforge
python -m pip wheel --no-deps -w dist-test .   # confirm it builds cleanly
```

## Versioning

Bump `version` in each `pyproject.toml` (and the `VERSION` constant in the
module) for every release. Tag the git repo with the same version:
`git tag v1.0.0 && git push --tags`.
