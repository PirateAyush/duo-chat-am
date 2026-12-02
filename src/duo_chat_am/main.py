"""The web server: every URL the app answers lives here."""

from fastapi import FastAPI

app = FastAPI(title="Duo chat")


@app.get("/healthz")
async def health() -> dict[str, str]:
    """Proves the server is up and answering. Docker and CI will call this later."""
    return {"status": "ok"}
