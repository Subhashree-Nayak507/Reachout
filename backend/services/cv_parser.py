import re
from io import BytesIO
from pypdf import PdfReader
from services.vocabulary import INTERESTS, SKILLS

HEADINGS = ("career summary", "summary", "profile", "objective", "education", "technical skills",
            "skills", "projects", "experience", "work experience", "achievements", "certifications")
BULLET = re.compile(r"^\s*[●•▪◦\-\*]\s*")
DASH = re.compile(r"\s+[—–-]\s+")


def read_pdf(raw: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(raw))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        raise ValueError("Could not read that PDF. Try another file or type a few lines instead.")


def find_terms(text: str, vocabulary: dict) -> list:
    text = text.lower()
    return [name for name, pattern in vocabulary.items() if re.search(pattern, text)]


def split_sections(text: str) -> dict:
    sections, current = {"top": []}, "top"
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower() in HEADINGS:
            current = stripped.lower()
            sections.setdefault(current, [])
        elif stripped:
            sections[current].append(stripped)
    return sections


def parse_education(lines):
    entries = []
    for line in lines:
        if not re.search(r"university|institute|college|school of|b\.?tech|m\.?tech|b\.?e\b|b\.?sc", line, re.I):
            continue
        line = " ".join(line.split())
        parts = DASH.split(line, maxsplit=1)
        entries.append({"institution": parts[0].strip(),
                        "detail": parts[1].strip() if len(parts) > 1 else ""})
    return entries[:3]


def parse_experience(lines):
    entries = []
    for line in lines:
        if BULLET.match(line):
            continue
        parts = DASH.split(" ".join(line.split()), maxsplit=1)
        if len(parts) == 2 and re.search(r"(19|20)\d\d", line):
            company = re.split(r",|\s\d{1,2}\s[A-Z][a-z]{2}\s|\s(?:19|20)\d\d", parts[1])[0].strip()
            entries.append({"role": parts[0].strip(), "company": company, "line": " ".join(line.split())})
    return entries[:5]


def _shorten(text, limit=150):
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(",;:—-") + "…"


def _metric(bullets):
    for bullet in bullets:
        m = re.search(r"(improv|reduc|cut|increas)\w*\s+([^.;]*?\d+(?:[–-]\d+)?%[^.;,]*)", bullet, re.I)
        if m:
            verb = {"improv": "improved", "reduc": "reduced", "cut": "cut", "increas": "increased"}[m.group(1).lower()]
            return f"{verb} {' '.join(m.group(2).split())}"
    return ""


def parse_projects(lines):
    projects, current = [], None
    for line in lines:
        header = re.match(r"^(.+?)\s+[—–-]\s+(.+?)\s*\|", line)
        if header and not BULLET.match(line):
            current = {"name": header.group(1).strip(), "tagline": header.group(2).strip(),
                       "stack": [], "bullets": []}
            projects.append(current)
        elif current is None:
            continue
        elif BULLET.match(line):
            current["bullets"].append(BULLET.sub("", line))
        elif current["bullets"]:
            current["bullets"][-1] += " " + line          # a wrapped bullet continues on the next line
        elif "·" in line or "+" in line:
            current["stack"] = [p.strip() for p in re.split(r"·|\s\+\s", line) if p.strip()]
    for p in projects:
        text = " ".join([p["name"], p["tagline"], " ".join(p["stack"]), " ".join(p["bullets"])])
        p["skills"] = find_terms(text, SKILLS) + find_terms(text, INTERESTS)
        p["metric"] = _metric(p["bullets"])
        p["summary"] = _shorten(p["bullets"][0]) if p["bullets"] else p["tagline"]
        del p["bullets"]
    return projects[:6]


def build_profile(text: str, name: str = "", about: str = "") -> dict:
    sections = split_sections(text)
    full = text + "\n" + about

    email = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text)
    github = re.search(r"github\.com/[\w-]+", text, re.I)
    linkedin = re.search(r"linkedin\.com/in/[\w-]+", text, re.I)

    if not name:
        first = sections["top"][0] if sections["top"] else ""
        looks_like_name = 0 < len(first.split()) <= 4 and not re.search(r"[\d@|]", first)
        name = first.title() if looks_like_name else ""

    projects = parse_projects(sections.get("projects", []))
    skills = find_terms(full, SKILLS)
    interests = find_terms(full, INTERESTS)

  
    summary = " ".join(sections.get("career summary", []) + sections.get("summary", [])
                       + sections.get("profile", []) + sections.get("objective", []))
    focus = find_terms(summary + " " + about, SKILLS) + find_terms(summary + " " + about, INTERESTS)

    return {
        "name": name or "Your name",
        "email": email.group(0) if email else "",
        "github": github.group(0) if github else "",
        "linkedin": linkedin.group(0) if linkedin else "",
        "skills": skills,
        "interests": interests,
        "focus": focus,
        "education": parse_education(sections.get("education", [])),
        "experience": parse_experience(sections.get("experience", []) + sections.get("work experience", [])),
        "projects": projects,
        "about": about.strip(),
    }
