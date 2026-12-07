import requests

from config import OLLAMA_MODEL, OLLAMA_URL
from services.matcher import best_project, lower_first
from services.vocabulary import show_list


HOOKS = {
    "sarvam-ai--vivek-raghavan": "the biometric architecture behind Aadhaar",
    "sarvam-ai--pratyush-kumar": "AI4Bharat",
    "yellow-ai--raghu-ravinutala": "Yellow Messenger and now Yellow.ai",
    "zerodha--kailash-nadh": "listmonk",
    "devrev--dheeraj-pandey": "Nutanix and now DevRev",
    "neysa--sharad-sanghi": "Netmagic",
    "atomicwork--vijay-rayapati": "Minjar",
    "cred--kunal-shah": "FreeCharge",
    "gupshup--beerud-sheth": "Elance",
    "hasura--tanmai-gopal": "Hasura",
    "postman--abhinav-asthana": "Postman",
    "skit-ai--akshay-deshraj": "Vernacular.ai and now Skit.ai",
}

def join_and(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def short_college(profile):
    education = profile.get("education") or []
    if not education:
        return ""
    name = education[0]["institution"]
    degree = education[0]["detail"].split(",")[0].split(" in ")[0].strip()  
    return f"{degree} student at {name}" if degree else f"student at {name}"


def polish(text):
    if not OLLAMA_URL:
        return text
    try:
        r = requests.post(OLLAMA_URL + "/api/generate", timeout=60, json={
            "model": OLLAMA_MODEL, "stream": False,
            "prompt": "Tighten this cold email. Keep every fact and every name, add nothing, "
                      "stay under 130 words, plain tone, no flattery.\n\n" + text})
        out = r.json().get("response", "").strip()
        return out if out and "Hi " in out else text
    except (requests.RequestException, ValueError):
        return text


def build_draft(profile, startup, founder):
    first = founder["name"].split()[0]
    college = short_college(profile)
    project, shared = best_project(profile, startup)
    if project is None and profile.get("projects"):
        project = profile["projects"][0]

    opening = f"I'm {profile['name']}" + (f", a {college}." if college else ".")
    hook = HOOKS.get(founder["id"])
    if hook:
        opening += f" I've followed your work on {hook}."

    interest = (f"{startup['name']} ({lower_first(startup['what'])}) "
                "is the kind of team I want to learn from.")

    para = ""
    if project:
        stack = join_and(project["stack"][:4])
        para = f"Recently I built {project['name']}: {project['tagline']}, using {stack}."
        if project.get("metric"):
            para += f" It {project['metric']}."
        if len(shared) >= 2:
            para += f" Closest overlap with {startup['name']}: {show_list(shared[:3])}."

    ask = ("I'm looking for an internship where I can ship real work. Would you be open to a "
           "15-minute chat, or could you point me to the right person on your team?")

    links = " | ".join(x for x in (
        "GitHub: " + profile["github"] if profile.get("github") else "",
        "LinkedIn: " + profile["linkedin"] if profile.get("linkedin") else "") if x)
    signature = profile["name"] + ("\n" + links if links else "")

    sections = [f"Hi {first},", f"{opening} {interest}", para, ask, f"Thanks,\n{signature}"]
    body = "\n\n".join(s for s in sections if s)
    subject = f"Internship interest at {startup['name']} from {profile['name']}"
    return subject, polish(body)
