"""Tests for the room rules alone: no HTTP, no server."""

import pytest

from duo_chat_am.rooms import CODE_ALPHABET, CODE_LENGTH, RoomError, Rooms


def test_create_gives_a_readable_code_and_a_first_member():
    rooms = Rooms()
    room, member = rooms.create("Asha")

    assert len(room.code) == CODE_LENGTH
    assert all(ch in CODE_ALPHABET for ch in room.code)
    assert room.members == {member.id: member}
    assert member.name == "Asha"


def test_second_person_can_join_but_not_a_third():
    rooms = Rooms()
    room, first = rooms.create(None)
    _, second = rooms.join(room.code, None)

    assert len(room.members) == 2
    assert first.id != second.id
    assert first.token != second.token

    with pytest.raises(RoomError) as err:
        rooms.join(room.code, None)
    assert err.value.code == "ROOM_FULL"


def test_codes_are_not_case_sensitive():
    rooms = Rooms()
    room, _ = rooms.create(None)

    joined_room, _ = rooms.join(f"  {room.code.lower()} ", None)
    assert joined_room is room


def test_unknown_code_is_refused():
    with pytest.raises(RoomError) as err:
        Rooms().join("NOPE42", None)
    assert err.value.code == "ROOM_NOT_FOUND"


@pytest.mark.parametrize(
    ("typed", "stored"), [(None, None), ("", None), ("   ", None), (" Bo ", "Bo")]
)
def test_names_are_optional_and_trimmed(typed, stored):
    _, member = Rooms().create(typed)
    assert member.name == stored
