# packagename

{{SUMMARY}}

[![CI](https://github.com/RECETOX/packagename/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/RECETOX/packagename/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/packagename)](https://pypi.org/project/packagename/)
[![Docs](https://readthedocs.org/projects/packagename/badge/?version=latest)](https://packagename.readthedocs.io/en/latest/)
[![codecov](https://codecov.io/gh/RECETOX/packagename/graph/badge.svg?branch=main)](https://codecov.io/gh/RECETOX/packagename)
[![CodeQL](https://github.com/RECETOX/packagename/actions/workflows/codeql.yml/badge.svg)](https://github.com/RECETOX/packagename/security/code-scanning)

## Template setup

This repository is a GitHub **template** for RECETOX Python packages. In a
copy of it:

1. Run `python configure.py --name my-package --summary "What it does"`
   (optional `--author` / `--email`) to rename every placeholder and path.
2. Follow the checklist the script prints (git init, GitHub repo, Read the
   Docs, Codecov, PyPI trusted publishing).
3. Delete `configure.py`.

The badges above point at the template itself; they start working once the
renamed repository is pushed under `RECETOX/`.

## Installation

```bash
uv add packagename    # recommended
pip install packagename
```

## Quickstart

```python
from packagename import hello

hello("RECETOX")
```

## Documentation

The documentation is built and hosted by **Read the Docs**:
[https://packagename.readthedocs.io/](https://packagename.readthedocs.io/).
`.readthedocs.yaml` is the whole hosting configuration (no secrets, no deploy
job), and CI runs the same build via
[docs.yml](https://github.com/RECETOX/github-actions/blob/main/.github/workflows/docs.yml),
so a broken doc fails the pull request instead of the website. Docs tooling is
declared in the `[docs]` extra of `pyproject.toml` - add it there with
`uv add --optional docs <package>`, never in a requirements file.

## Development

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the
contribution flow and [DEVELOPMENT.md](DEVELOPMENT.md) for the local setup.
CI is a thin caller of the shared reusable workflows in
[RECETOX/github-actions](https://github.com/RECETOX/github-actions).

## Citation

If you use packagename in your research, please cite it as described in
[CITATION.cff](CITATION.cff).

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE).
