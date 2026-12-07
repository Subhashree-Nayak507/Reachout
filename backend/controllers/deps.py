import re
from fastapi import HTTPException, Request
from models import profile as profile_model
from models import startup as startup_model

SID_PATTERN = re.compile(r"^[a-f0-9]{32}$")


def session_id(request: Request) -> str:
    return request.state.sid


def require_profile(request: Request) -> dict:
    profile = profile_model.load(session_id(request))
    if not profile:
        raise HTTPException(400, "Add your background first")
    return profile


def require_person(person_id: str):
    found = startup_model.get_person(person_id)
    if not found:
        raise HTTPException(404, "Person not found")
    return found
