
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import VERIFY_SMTP  # noqa: E402
from models import startup as startup_model  # noqa: E402
from services import verifier  # noqa: E402

parser = argparse.ArgumentParser()
parser.add_argument("--limit", type=int, default=0, help="only check the first N founders")
args = parser.parse_args()

people = [(s, f) for s in startup_model.all_startups() for f in s["founders"]]
if args.limit:
    people = people[: args.limit]

results, domains = [], {}
for startup, founder in people:
    checks = verifier.check_founder(founder["name"], startup["domain"], probe=VERIFY_SMTP)
    domains[startup["domain"]] = checks[0]["mx"]
    results.append({"company": startup["name"], "founder": founder["name"], "checks": checks})
    verdicts = ", ".join(f"{c['address'].split('@')[0]}={c['verdict']}" for c in checks)
    print(f"{startup['name']:<18} {founder['name']:<22} {verdicts}")

out = Path(__file__).resolve().parent.parent / "data" / "email_sample.json"
out.write_text(json.dumps(results, indent=1), encoding="utf-8")

verdicts = Counter(c["verdict"] for r in results for c in r["checks"])
mx_ok = sum(1 for v in domains.values() if v)

print(f"Founders checked: {len(results)} across {len(domains)} domains")
print(f"Domains with a mail server (MX): {mx_ok} of {len(domains)}")
print(f"SMTP probing: {'on' if VERIFY_SMTP else 'off'}")
print("Address verdicts:", dict(verdicts))
print(f"Saved to {out}")
