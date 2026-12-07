"""Chat rooms, kept in the server's memory.

Nothing in this file knows about HTTP or WebSockets. It only knows the rules:
a room has a code, holds at most two people, and each person gets a secret token.
"""

import secrets
from dataclasses import dataclass, field

CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no 0/O or 1/I/L: easy to read aloud
CODE_LENGTH = 6
MAX_MEMBERS = 2


class RoomError(Exception):
    """A request we refuse, with a short code the browser can react to."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass
class Member:
    id: str  # public: the other person sees it, to tell whose message is whose
    token: str  # secret: proves "I am this member" when connecting
    name: str | None  # None means the screen shows "You" / "Them"


@dataclass
class Room:
    code: str
    members: dict[str, Member] = field(default_factory=dict)  # member id -> member


class Rooms:
    """Every open room, looked up by its code."""

    def __init__(self) -> None:
        self._rooms: dict[str, Room] = {}

    def create(self, name: str | None) -> tuple[Room, Member]:
        room = Room(code=self._new_code())
        self._rooms[room.code] = room
        return room, self._add_member(room, name)

    def join(self, code: str, name: str | None) -> tuple[Room, Member]:
        room = self.get(code)
        if len(room.members) >= MAX_MEMBERS:
            raise RoomError("ROOM_FULL", "This room already has two people")
        return room, self._add_member(room, name)

    def get(self, code: str) -> Room:
        room = self._rooms.get(code.strip().upper())
        if room is None:
            raise RoomError("ROOM_NOT_FOUND", "No room with that code")
        return room

    def _add_member(self, room: Room, name: str | None) -> Member:
        member = Member(
            id=secrets.token_hex(4),
            token=secrets.token_urlsafe(24),
            name=(name or "").strip() or None,  # blank or spaces-only means "no name"
        )
        room.members[member.id] = member
        return member

    def _new_code(self) -> str:
        while True:
            code = "".join(secrets.choice(CODE_ALPHABET) for _ in range(CODE_LENGTH))
            if code not in self._rooms:
                return code
