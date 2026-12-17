#!/usr/bin/env python3
"""Turn the RECETOX Python package template into a concrete package.

Replaces the package-name tokens (packagename / Packagename / PACKAGENAME),
the {{SUMMARY}} placeholder and the default RECETOX Maintainers author in
every text file and path below this directory, then prints the manual steps
that remain. Run it inside a fresh copy of the template repository:

    python configure.py --name my-package --summary "Converts XYZ to ABC"

Standard library only; run it before `git init` (or on a clean tree) so you
can review the result with `git diff`-style tooling afterwards.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

NAME_TOKENS = ("packagename", "Packagename", "PACKAGENAME")
SUMMARY_TOKEN = "{{SUMMARY}}"
DEFAULT_AUTHOR = "RECETOX Maintainers"
DEFAULT_EMAIL = "recetox@recetox.chem.ucl.ac.uk"
VALID_NAME = re.compile(r"^[a-z][a-z0-9._-]*$")
SELF_NAME = "configure.py"

MANUAL_STEPS = """\
Next steps for '{name}':
   1. Review the result (grep for '{name}' leftovers and TODOs); fix
      CITATION.cff authorship and any docs URLs if needed.
   2. uv is the only supported Python tool here (RECETOX policy D7) - there is
      no poetry/conda/setup.py fallback. Re-lock now that the name changed:
          uv lock && uv sync --extra test && uv run pytest
      Commit pyproject.toml AND uv.lock together; CI runs `uv sync --locked`.
   3. git init -b main && git add -A && git commit -m "Initial commit from python-package-template"
      Create the repository on GitHub, then:
      git remote add origin git@github.com:RECETOX/{name}.git && git push -u origin main
   4. Delete configure.py.
   5. Read the Docs (the only docs host for Python packages, policy D2'):
      readthedocs.org -> your RECETOX account -> Add Project -> from a Git
      repository -> pick RECETOX/{name}. Nothing else to configure and nothing
      to hand over: .readthedocs.yaml is the complete build configuration (RTD
      ignores its dashboard settings when that file exists), RTD pulls from
      GitHub by itself, and there is no secret, token or webhook to set up.
      Slug note: RTD serves https://<name>.readthedocs.io/ with underscores
      turned into dashes; README badges and the pyproject Documentation URL must
      use that exact slug.
      GitHub Pages is NOT used for Python docs any more.
   6. Codecov: add the repository there and store the upload token as the
      CODECOV_TOKEN repository secret.
   7. PyPI trusted publishing (no API token):
      - create the repository environment "pypi" (Settings -> Environments);
      - on pypi.org add a trusted publisher: owner RECETOX, repository {name},
        workflow name "CI", workflow file ".github/workflows/ci.yml",
        environment "pypi";
      - repeat on test.pypi.org for the workflow_dispatch dry run.
   8. Once the RTD build is green, check the docs URL everywhere: the docs badge
      in README.md and [project.urls] Documentation in pyproject.toml must both
      point at the RTD slug from step 5. A wrong-slug badge looks fine forever
      while pointing at a site that does not exist - check the URL, not the badge.
   9. Copy PULL_REQUEST_TEMPLATE.md, ISSUE_TEMPLATE/ and CODEOWNERS.example
      from RECETOX/github-actions docs-templates into .github/.
  10. Branch protection on main: require the ci and docs jobs; add CODEOWNERS
      review.
  11. Releasing later (the only supported flow):
          uv version --bump minor && uv lock
          git commit -am "release: v0.2.0" && git tag v0.2.0 && git push --follow-tags
          gh release create v0.2.0 --generate-notes   # publishes with uv + OIDC
      Never edit the version by hand and never add setuptools-scm - the CI
      release gate compares tag, pyproject.toml and uv.lock.
"""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--name",
        required=True,
        help="new package name: lowercase letters, digits, '.', '-', '_' "
        "(e.g. my-package)",
    )
    parser.add_argument(
        "--summary",
        default="One-line summary of what this package does.",
        help="short description used in pyproject.toml, README and docs",
    )
    parser.add_argument(
        "--author", default=DEFAULT_AUTHOR, help="maintainer display name"
    )
    parser.add_argument("--email", default=DEFAULT_EMAIL, help="maintainer email")
    args = parser.parse_args(argv)
    if not VALID_NAME.match(args.name):
        parser.error(
            f"--name {args.name!r} is not a valid Python package name "
            "(use lowercase letters, digits, '.', '-', '_')"
        )
    if args.name in NAME_TOKENS:
        parser.error("--name must differ from the template placeholder 'packagename'")
    return args


def build_patterns(args: argparse.Namespace) -> list[tuple[re.Pattern[str], object]]:
    """Ordered (pattern, replacement) pairs; the name pattern comes first."""
    title = args.name[0].upper() + args.name[1:]
    mapping = {
        "packagename": args.name,
        "Packagename": title,
        "PACKAGENAME": args.name.upper(),
    }

    def name_repl(match: re.Match[str]) -> str:
        return mapping[match.group(0)]

    return [
        (re.compile("|".join(map(re.escape, NAME_TOKENS))), name_repl),
        (re.compile(re.escape(SUMMARY_TOKEN)), lambda m: args.summary),
        (re.compile(re.escape(DEFAULT_AUTHOR)), lambda m: args.author),
        (re.compile(re.escape(DEFAULT_EMAIL)), lambda m: args.email),
    ]


def iter_text_files(root: Path, skip_self: bool = True):
    """Yield (path, text) for UTF-8 decodable files below root."""
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        if ".git" in path.parts or (skip_self and path.name == SELF_NAME):
            continue
        try:
            text = path.read_bytes().decode("utf-8")
        except (OSError, UnicodeDecodeError):
            continue  # binary or unreadable: leave untouched
        yield path, text


def rewrite_files(root: Path, patterns, self_path: Path) -> int:
    changed = 0
    for path, text in iter_text_files(root, skip_self=True):
        if path == self_path:
            continue
        new = text
        for pattern, repl in patterns:
            new = pattern.sub(repl, new)  # type: ignore[arg-type]
        if new != text:
            path.write_bytes(new.encode("utf-8"))
            changed += 1
    return changed


def rename_paths(root: Path, name_pattern: re.Pattern[str], mapping) -> int:
    renamed = 0
    paths = [
        p
        for p in root.rglob("*")
        if ".git" not in p.parts and p != root and p.exists()
    ]
    for path in sorted(paths, key=lambda p: len(p.parts), reverse=True):
        if not path.exists():
            continue
        new_name = name_pattern.sub(mapping, path.name)
        if new_name != path.name:
            target = path.with_name(new_name)
            if target.exists():
                sys.exit(f"refusing to rename {path}: {target} already exists")
            path.rename(target)
            renamed += 1
    return renamed


def find_leftovers(root: Path, patterns) -> list[str]:
    warnings = []
    for path, text in iter_text_files(root):
        hits = sorted({m.group(0) for pattern, _ in patterns for m in pattern.finditer(text)})
        if hits:
            warnings.append(f"  {path}: {', '.join(hits)}")
    return warnings


def relock(root: Path) -> None:
    """Regenerate uv.lock after the rename (uv-only policy D7)."""
    if not (root / "uv.lock").is_file():
        return
    if not shutil.which("uv"):
        print("\nNOTE - uv is not on PATH: run 'uv lock' manually before pushing"
              " (CI installs strictly from uv.lock).")
        return
    proc = subprocess.run(["uv", "lock"], cwd=root, capture_output=True, text=True)
    if proc.returncode:
        print("\nWARNING - 'uv lock' failed; fix it and re-run before pushing:")
        print(proc.stderr.strip()[-500:])
    else:
        print("Re-locked uv.lock for the new project name.")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    script = Path(__file__).resolve()
    root = script.parent
    patterns = build_patterns(args)

    files_changed = rewrite_files(root, patterns, script)
    renamed = rename_paths(root, patterns[0][0], patterns[0][1])
    relock(root)

    print(f"Rewrote {files_changed} file(s), renamed {renamed} path(s) to '{args.name}'.")
    if not args.name.isidentifier():
        module = args.name.replace("-", "_").replace(".", "_")
        print(
            f"\nWARNING - '{args.name}' is not a valid import identifier.\n"
            f"  Python modules must be valid identifiers, so use '{module}' as the\n"
            f"  import name: rename src/{args.name} to src/{module}, and update the\n"
            f"  'from {args.name} import ...' statements, --cov={args.name} in\n"
            f"  pyproject.toml, and the mkdocstrings paths. Alternatively re-run\n"
            f"  configure.py with --name {module}."
        )
    # Only the name and summary patterns can leave real leftovers; the author
    # patterns legitimately keep their default values when not overridden.
    leftovers = find_leftovers(root, patterns[:2])
    if leftovers:
        print("\nWARNING - template tokens still present in:")
        print("\n".join(leftovers))
    print(MANUAL_STEPS.format(name=args.name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
