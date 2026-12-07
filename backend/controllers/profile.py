from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from config import MAX_CV_BYTES
from controllers.deps import session_id
from models import outreach as outreach_model
from models import profile as profile_model
from services import cv_parser

router = APIRouter(prefix="/api/profile", tags=["profile"])

@router.get("")
def get_profile(request: Request):
    return profile_model.load(session_id(request)) or {}


@router.post("")
async def create_profile(request: Request, name: str = Form(""), about: str = Form(""),
                         cv: UploadFile | None = File(None)):
    text = ""
    if cv is not None and cv.filename:
        raw = await cv.read()
        if len(raw) > MAX_CV_BYTES:
            raise HTTPException(413, "That file is over 5 MB")
        try:
            text = cv_parser.read_pdf(raw)
        except ValueError as e:
            raise HTTPException(400, str(e))
    if not text.strip() and not about.strip():
        raise HTTPException(400, "Upload a CV or write a few lines about yourself")

    profile = cv_parser.build_profile(text, name.strip(), about)
    if not profile["skills"] and not profile["interests"]:
        raise HTTPException(400, "No skills or interests were found. Add a few lines about what you build.")
    profile_model.save(session_id(request), profile)
    return profile


@router.delete("")
def reset(request: Request):
    sid = session_id(request)
    profile_model.delete(sid)
    outreach_model.clear(sid)
    return {"ok": True}
