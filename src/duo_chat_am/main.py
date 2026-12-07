"""The web server: every URL the app answers lives here."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from duo_chat_am.rooms import RoomError, Rooms

app = FastAPI(title="Duo chat")
rooms = Rooms()

# Which HTTP status each of our errors becomes.
ERROR_STATUS = {
    "ROOM_NOT_FOUND": 404,  # Not Found: nothing exists with that code
    "ROOM_FULL": 409,  # Conflict: the request is fine, but clashes with the room's current state
}


class EnterRequest(BaseModel):
    """Body of "create a room" and "join a room": just an optional name."""

    name: str | None = Field(default=None, max_length=20)


class SeatResponse(BaseModel):
    """What the browser needs to connect to the chat. The token must stay secret."""

    room_code: str
    member_id: str
    token: str


@app.exception_handler(RoomError)
async def room_error(request: Request, exc: RoomError) -> JSONResponse:
    return JSONResponse(
        status_code=ERROR_STATUS.get(exc.code, 400),
        content={"code": exc.code, "message": exc.message},
    )


@app.get("/healthz")
async def health() -> dict[str, str]:
    """Proves the server is up and answering. Docker and CI will call this later."""
    return {"status": "ok"}


@app.post("/rooms", status_code=201)
async def create_room(body: EnterRequest) -> SeatResponse:
    room, member = rooms.create(body.name)
    return SeatResponse(room_code=room.code, member_id=member.id, token=member.token)


@app.post("/rooms/{code}/join")
async def join_room(code: str, body: EnterRequest) -> SeatResponse:
    room, member = rooms.join(code, body.name)
    return SeatResponse(room_code=room.code, member_id=member.id, token=member.token)
