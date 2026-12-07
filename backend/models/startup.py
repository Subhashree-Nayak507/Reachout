import json
from config import DATA_FILE

with open(DATA_FILE, encoding="utf-8") as f:
    STARTUPS = json.load(f)

_PEOPLE = {}
for _startup in STARTUPS:
    for _founder in _startup["founders"]:
        _PEOPLE[_founder["id"]] = (_startup, _founder)


def all_startups():
    return STARTUPS


def get_person(person_id):
    return _PEOPLE.get(person_id)


def counts():
    return {"startups": len(STARTUPS), "founders": len(_PEOPLE)}
