# Contributing

## Environment and dependencies

Install Git, Python 3.12 or later, `uv`, and Node.js 24 or later with npm. Run
`tools/env.sh` from any directory in the repository to sync the locked Python
dependencies, install `prek` Git hooks, download the Vale release pinned in `.vale.ini`
to `.venv/bin/vale` if it's missing or outdated, fetch Vale styles, run `npm ci`, and
create `.env` and `.env.leave` if they aren't present. Use `tools/env.sh --upgrade` to
upgrade Python dependencies before setup.

Add Python development dependencies to the appropriate group in `pyproject.toml`
(`lint`, `spell`, `test`, `coverage`, `types`, `format`, `prek`, or the aggregate `dev`
group). Pin each development dependency to the exact version resolved in `uv.lock`, then
update and commit `uv.lock`:

```sh
uv add --dev package-name
uv lock
uv lock --check
uv sync --locked --all-groups
uv run --no-sync prek run --all-files sync-with-uv
```

Use `uv add --group <group> package-name` for another dependency group, or edit the
project metadata and run `uv lock` when needed. Set the exact pin to the version
selected by the lockfile. Leave runtime dependencies in `[project.dependencies]`
unpinned. The `dev` group includes all groups for the complete local environment. The
`format` group includes `prek` for its text file sorting hook; CI selects only the
groups each independent job needs. Update npm development dependencies with
`npm install --save-dev package-name` and commit both `package.json` and
`package-lock.json`. Dependabot checks npm and GitHub Actions dependencies weekly.
Dependabot security updates run independently when enabled in repository settings.

## Tests and checks

Run tests and coverage from the repository root:

```sh
uv run pytest
uv run pytest --cov
uv run pytest --iso
```

The pytest-castcheck plugin checks executed `typing.cast` calls in the package and tests
at runtime. The `tools/` directory is excluded because the plugin doesn't support its
parameterized cast targets.

Fixture bundles live under `tests/fixtures/` and load through the root `conftest.py`.
The `data_path` and `data` fixtures in `data.py` use files under `tests/data/`. The
`utc`, `today`, `tomorrow`, and `month` fixtures in `clocks.py` return fixed values.
Request `utc_frozen` to freeze the clock at `utc` with `time-machine` for one test. The
minimum-runtime-dependency CI job installs the locked `test` dependency group while
preserving the resolved runtime versions.

The isolated coverage report enforces the configured 100% minimum for each source file
using its mapped tests. Files normally map to corresponding test paths; configure
exceptions under `[tool.coverage-isolate.test-paths]` in `pyproject.toml`. The aggregate
coverage check also covers package initializers, which the default isolated report
excludes. Generated version files are omitted from both reports. `tools/linters.sh` runs
Ruff, `basedpyright`, `codespell`, and Vale (errors only). The spelling and prose checks
respect Git's ignore rules. The lint script syncs Vale styles before checking, so it
needs network access. `tools/formatters.sh` runs Ruff format, Prettier, `Taplo`, and
sorts `.txt` files. These scripts apply formatting changes; review the resulting diff.

Ruff owns lint diagnostics shared with `basedpyright`. The overrides in `pyproject.toml`
name the corresponding Ruff rules; `basedpyright` keeps strict type checking enabled.
Configure lint exceptions through Ruff, including its existing test exceptions for
unused function parameters and private-member access. Keep these mappings aligned when
changing either tool's rules or versions.

Projects with optional dependencies should check both the base installation without
extras and supported integrations with their extras installed. Include the relevant
extras in the minimum-runtime-dependency job's install target, such as
`".[integration]"`, and preserve the resolved versions when installing test tools.
Verify that integration tests run in that job; skipped tests don't validate the extra.
Keep the base installation check in a separate environment so test dependencies don't
hide an undeclared runtime dependency.

`uv run prek run --all-files` runs the configured hooks against all files. The hooks
include Ruff lint and format, `codespell`, `Taplo`, `basedpyright`, `.txt` sorting,
standard file checks, Vale, and Prettier. `tools/env.sh` installs the Git hooks so
`prek` runs on commits. The `sync-with-uv` hook keeps hook revisions aligned with Python
packages in `uv.lock`; run it after changing hook revisions or relevant dependencies,
then review and commit the lockfile changes.

Run `python tools/update_dependencies.py` to update exact-pinned Python dependencies in
the project and dependency groups, and the Vale release pin in `.vale.ini`. The script
updates `pyproject.toml` and `uv.lock` through `uv`, resolving all exact pins together,
formats the manifest, and runs the `sync-with-uv` hook. If the hook reports a failure,
the script runs it again to verify any updates and reports an error if it still fails.
Review the changes. This script doesn't update npm packages or GitHub Actions.

The weekly **Update dependencies** workflow runs the dependency update script and opens
or updates a pull request when it finds changes. It can also be started manually from
the Actions tab. Enable **Allow GitHub Actions to create and approve pull requests**
under repository settings, Actions, General, Workflow permissions. The workflow uses
`GITHUB_TOKEN`, so approve the pull request's workflow runs to start CI. CI checks that
`sync-with-uv` leaves tracked files unchanged on every pull request.

## Agent instructions and skills

Persistent repository guidance lives in the root `AGENTS.md`. Focused, task-specific
Agent Skills live under `.agents/skills/`; each skill has a `SKILL.md` with metadata
that helps compatible agents discover when to use it. `AGENTS.md` describes project-wide
expectations, while skills provide checklists for particular tasks. Contributors can
extend or maintain skills by adding a narrowly scoped directory and a valid `SKILL.md`,
then updating its instructions when project workflows change. See the
[Agent Skills specification](https://agentskills.io/specification) for the format.

Fixture and test selection guidance lives in `.agents/skills/testing/SKILL.md`. Adapt
the root instructions and repository skills when initializing a project, and keep setup
and check commands in this guide.

Projects created from this template should set the `Template-Revision` field in
`.agents/skills/update-from-template/HISTORY.md` to the full upstream commit SHA used at
adoption. For later updates, compare and migrate template changes while preserving local
customizations, run the relevant checks above, and update that history file only after
the migration succeeds. It also keeps the persistent record of intentionally skipped
changes; the skill instructions remain unchanged.

## Pull requests and CI

Open a pull request against `main`. CI keeps checks in separate jobs: pytest on Python
3.12 through 3.15, pytest against the lowest compatible runtime dependencies on Python
3.12, Ruff, `basedpyright`, formatting (Ruff, Prettier, `Taplo`, text file sorting),
spelling, Vale, coverage, and wheel validation on each supported Python version. The
wheel check runs outside the checkout in a clean environment and verifies the version,
type marker, and a public API operation. During initialization, replace the placeholder
operation with package behavior that also loads required resources when applicable. Run
the relevant local commands and ensure CI passes. Update tests and documentation when
behavior or contributor instructions change.

## Releases

`hatch-vcs` reads the package version from Git tags. Create and publish a GitHub Release
with a version tag such as `1.2.3` or `v1.2.3`; the optional `v` is removed for
comparison with the package version. The published-release event starts
`.github/workflows/publish.yml`. It runs CI first, builds the distribution, verifies
that the release tag matches the built version, then publishes to PyPI through trusted
publishing.

Before releasing, ensure the tag resolves to the intended source commit, the matching
PyPI project exists, and trusted publishing is configured for this repository's `pypi`
GitHub environment. A tag that doesn't match the package version fails validation and
isn't published.
