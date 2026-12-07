import json
from config import PROFILE_DIR

def _path(sid):
    return PROFILE_DIR / f"{sid}.json"


def load(sid):
    path = _path(sid)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save(sid, profile):
    _path(sid).write_text(json.dumps(profile, indent=2), encoding="utf-8")


def delete(sid):
    _path(sid).unlink(missing_ok=True)
