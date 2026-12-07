import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from models import startup as startup_model
from services.vocabulary import show, show_list

def lower_first(text: str) -> str:
    word = text.split()[0]
    if word.lower() in {"india's", "indian"} or not word[1:].islower():
        return text
    return text[0].lower() + text[1:]


def user_terms(profile: dict) -> set:
    return set(profile["skills"]) | set(profile["interests"])


def shared_terms(profile: dict, startup: dict) -> list:
    terms = user_terms(profile)
    return [t for t in startup["tags"] if t in terms]


def best_project(profile: dict, startup: dict):
    """The project that shares the most tags with the startup, with the tags it shares."""
    best, best_shared, best_key = None, [], (-1, False)
    for project in profile.get("projects", []):
        shared = [t for t in startup["tags"] if t in project.get("skills", [])]
        key = (len(shared), bool(project.get("metric")))     # a tie goes to the project with a measured result
        if key > best_key:
            best, best_shared, best_key = project, shared, key
    return best, best_shared


def role_bonus(role: str) -> int:
    if re.search(r"\bcto\b|chief technology", role.lower()):
        return 8
    return 3


def _profile_text(profile: dict) -> str:
    parts = [" ".join(sorted(user_terms(profile))), profile.get("about", "")]
    for p in profile.get("projects", []):
        parts.append(f"{p['name']} {p['tagline']}")
    return " ".join(parts)


def _reason(profile, startup, founder, shared, project, project_shared):
    first = founder["name"].split()[0]
    technical = role_bonus(founder["role"]) > 3
    if project and len(project_shared) >= 2:
        reason = (f"Your {project['name']} project uses {show_list(project_shared[:3])}. "
                  f"{startup['name']} ({lower_first(startup['what'])}) covers similar ground.")
    elif shared:
        reason = (f"You share {show_list(shared[:3])} with {startup['name']}, "
                  f"which builds {startup['what'][0].lower() + startup['what'][1:]}.")
    else:
        reason = (f"No direct skill overlap. It is a stretch, but {startup['name']} "
                  f"works on {startup['what'][0].lower() + startup['what'][1:]}.")
    if technical:
        reason += f" {first} is the CTO, so likely the one who hires engineers."
    return reason


def rank(profile: dict) -> list:
    startups = startup_model.all_startups()
    docs = [" ".join(s["tags"]) + " " + s["what"] + " " + s["why"] for s in startups]
    matrix = TfidfVectorizer(stop_words="english").fit_transform(docs + [_profile_text(profile)])
    similarity = cosine_similarity(matrix[-1], matrix[:-1])[0]

    results = []
    for startup, sim in zip(startups, similarity):
        shared = shared_terms(profile, startup)
        project, project_shared = best_project(profile, startup)
        points = len(shared) + sum(1 for t in shared if t in profile.get("focus", []))
        base = (60 * min(1.0, points / (len(startup["tags"]) + 1))
                + 25 * min(1.0, float(sim) * 2)
                + (7 if len(project_shared) >= 2 else 0))
        for founder in startup["founders"]:
            score = min(100, round(base + role_bonus(founder["role"])))
            results.append({
                "person_id": founder["id"], "company": startup["name"], "founder": founder["name"],
                "role": founder["role"], "what": startup["what"], "hq": startup["hq"],
                "tags": startup["tags"], "score": score,
                "shared": [show(t) for t in shared],
                "reason": _reason(profile, startup, founder, shared, project, project_shared),
            })
    return sorted(results, key=lambda r: (-r["score"], r["company"], r["founder"]))
