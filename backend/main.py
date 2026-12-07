import uuid

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from config import DIST_DIR, SESSION_COOKIE
from controllers import matches, outreach, profile
from controllers.deps import SID_PATTERN
from database import init_db

init_db()

app = FastAPI(title="Reachout")


@app.middleware("http")
async def attach_session(request: Request, call_next):
    sid = request.cookies.get(SESSION_COOKIE, "")
    is_new = not SID_PATTERN.match(sid)
    if is_new:
        sid = uuid.uuid4().hex
    request.state.sid = sid
    response = await call_next(request)
    if is_new:
        response.set_cookie(SESSION_COOKIE, sid, max_age=60 * 60 * 24 * 90,
                            httponly=True, samesite="lax")
    return response


app.include_router(profile.router)
app.include_router(matches.router)
app.include_router(outreach.router)


@app.get("/api/health", tags=["meta"])
def health():
    return {"ok": True}


if DIST_DIR.exists():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(DIST_DIR / "index.html")
else:
    @app.get("/", include_in_schema=False)
    def index():
        return {"message": "Frontend not built yet. Run: cd frontend && npm install && npm run build"}
