from fastapi import APIRouter, Request

from controllers.deps import require_person, require_profile
from models import outreach as outreach_model
from models import startup as startup_model
from controllers.deps import session_id
from services import matcher, verifier

router = APIRouter(prefix="/api", tags=["matches"])

@router.get("/meta")
def meta():
    tags = sorted({t for s in startup_model.all_startups() for t in s["tags"]})
    return {**startup_model.counts(), "tags": tags}


@router.get("/matches")
def list_matches(request: Request, q: str = "", tag: str = ""):
    rows = matcher.rank(require_profile(request))
    contacted = {o["person_id"]: o["status"] for o in outreach_model.list_all(session_id(request))}
    q = q.strip().lower()
    result = []
    for row in rows:
        if tag and tag not in row["tags"]:
            continue
        if q and q not in (row["company"] + " " + row["founder"] + " " + row["what"]).lower():
            continue
        row["status"] = contacted.get(row["person_id"])
        result.append(row)
    return result


@router.get("/people/{person_id}")
def person_detail(person_id: str, request: Request):
    startup, founder = require_person(person_id)
    profile = require_profile(request)
    match = next(r for r in matcher.rank(profile) if r["person_id"] == person_id)
    saved = outreach_model.get(session_id(request), person_id)
    return {
        "company": startup["name"], "what": startup["what"], "why": startup["why"], "hq": startup["hq"],
        "tags": startup["tags"], "domain": startup["domain"], "source": startup["source"],
        "founder": {"id": founder["id"], "name": founder["name"], "role": founder["role"],
                    "background": founder["background"]},
        "others": [f["name"] for f in startup["founders"] if f["id"] != person_id],
        "match": {"score": match["score"], "reason": match["reason"], "shared": match["shared"]},
        "email_candidates": verifier.candidates(founder["name"], startup["domain"]),
        "outreach": saved,
    }


@router.post("/people/{person_id}/verify")
def verify(person_id: str):
    startup, founder = require_person(person_id)
    return verifier.check_founder(founder["name"], startup["domain"])
