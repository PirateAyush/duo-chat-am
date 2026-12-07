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

## Step 2: First server

- `uvicorn duo_chat_am.main:app`: uvicorn imports the module and serves the variable `app`.
- Request path: browser → TCP to port 8000 → uvicorn (reads HTTP) → ASGI → FastAPI (finds the route)
  → my function → dict turned into JSON → HTTP response back.
- `async def`: while one request waits, others run. Important for long-lived chat connections.
- 404 = no route for that path. 405 = route exists, but not for that method.
- Only one program can listen on a port ("Address already in use").
- `127.0.0.1` = this machine only. `0.0.0.0` = any network interface, needed inside Docker.
- `TestClient` calls the app in memory through ASGI, with no real port, so tests are fast.

## Step 3a: Rooms

- `rooms.py` holds the rules only (no FastAPI), so they're easy to test. `main.py` just turns HTTP
  into calls to it.
- Codes and tokens use `secrets`, not `random`: they must be unguessable.
- `member.id` is public (shown to the other person). `member.token` is secret (proves who I am).
  Never use one value for both.
- Rooms live in memory: a server restart deletes them all. That matches "messages last for the session".
- Pydantic checks the body before my code runs: a name over 20 characters gets 422 automatically.
- 201 = created something new. 404 = doesn't exist. 409 = exists, but my request conflicts with its
  state (room full).
- One exception handler turns every `RoomError` into JSON with the right status.
