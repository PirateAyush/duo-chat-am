# Notes

My own explanations of how this project works.

## Step 1: Project setup

- `uv init --package --python 3.12`: creates a project with the `src/` layout, so code can only be
  imported once it's installed, and tests run against the real installed code.
- `pyproject.toml`: what I ask for (dependencies, tool settings). I edit it, or `uv add` does.
- `uv.lock`: the exact versions uv picked. Only uv writes it. Committed, so laptop, CI and server
  install identical versions.
- `.python-version`: which Python version to use (3.12). Read by uv, and later by CI and Docker.
- `--dev` packages (pytest, ruff, httpx2): needed for development and CI, left out of the production image.
- The folder must be inside `~/personal/`: my `~/.gitconfig` uses my personal name and email there.
- The remote uses `github-personal`: the SSH alias that uses my personal key, never the office one.
- Pre-commit hook: format check, lint, tests. Exit code 5 ("no tests yet") is allowed; real failures
  stop the commit.
