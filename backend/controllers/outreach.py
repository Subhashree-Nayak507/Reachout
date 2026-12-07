from fastapi import APIRouter, HTTPException, Request

from controllers.deps import require_person, require_profile, session_id
from models import outreach as outreach_model
from models import startup as startup_model
from schemas import DraftBody, DraftRequest, StatusBody
from services import drafter, mailer

router = APIRouter(prefix="/api", tags=["outreach"])

@router.post("/people/{person_id}/draft")
def get_draft(person_id: str, req: DraftRequest, request: Request):
    profile = require_profile(request)
    startup, founder = require_person(person_id)
    saved = None if req.fresh else outreach_model.get(session_id(request), person_id)
    if saved:
        return {"subject": saved["subject"], "body": saved["body"], "saved": True}
    subject, body = drafter.build_draft(profile, startup, founder)
    return {"subject": subject, "body": body, "saved": False}


@router.put("/people/{person_id}/draft")
def save_draft(person_id: str, draft: DraftBody, request: Request):
    require_person(person_id)
    outreach_model.save_draft(session_id(request), person_id, draft.subject, draft.body)
    return {"ok": True}


@router.post("/people/{person_id}/send")
def send_test(person_id: str, draft: DraftBody, request: Request):
    require_person(person_id)
    sid = session_id(request)
    where = mailer.send_test(sid, person_id, draft.subject, draft.body)
    outreach_model.mark_sent(sid, person_id, draft.subject, draft.body)
    return {"ok": True, "message": where}


@router.patch("/people/{person_id}/status")
def change_status(person_id: str, req: StatusBody, request: Request):
    require_person(person_id)
    if req.status not in outreach_model.STATUSES:
        raise HTTPException(400, "Unknown status")
    if not outreach_model.set_status(session_id(request), person_id, req.status, req.note):
        raise HTTPException(404, "Save a draft for this person first")
    return {"ok": True}


@router.get("/outreach")
def list_outreach(request: Request):
    rows = outreach_model.list_all(session_id(request))
    for row in rows:
        startup, founder = startup_model.get_person(row["person_id"])
        row["company"], row["founder"], row["role"] = startup["name"], founder["name"], founder["role"]
    return rows
