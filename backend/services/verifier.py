import random
import smtplib
import socket
import string
from concurrent.futures import ThreadPoolExecutor
import dns.resolver
from config import VERIFY_SMTP

PATTERNS = ("{first}@", "{first}.{last}@", "{first}{last}@", "{f}{last}@")

def candidates(name: str, domain: str) -> list:
    parts = name.lower().replace(".", "").replace("'", "").split()
    first, last = parts[0], parts[-1]
    addresses = []
    for pattern in PATTERNS:
        address = pattern.format(first=first, last=last, f=first[0]) + domain
        if address not in addresses:        # single-word names make some patterns identical
            addresses.append(address)
    return addresses


_mx_cache = {}
_dns_ok = None


def dns_works() -> bool:
    global _dns_ok
    if _dns_ok is None:
        try:
            dns.resolver.resolve("gmail.com", "MX", lifetime=6)
            _dns_ok = True
        except Exception:
            return False        
    return _dns_ok


def mx_host(domain: str):
    if domain in _mx_cache:
        return _mx_cache[domain]
    try:
        records = dns.resolver.resolve(domain, "MX", lifetime=6)
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
        if not dns_works():
            return None
        host = ""
    except Exception:
        return None
    else:
        host = sorted(records, key=lambda r: r.preference)[0].exchange.to_text().rstrip(".")
    _mx_cache[domain] = host
    return host


def _rcpt(server, address):
    server.mail("check@" + socket.getfqdn())
    return server.rcpt(address)[0]


def smtp_probe(address: str, host: str) -> str:
    domain = address.split("@")[1]
    junk = "".join(random.choices(string.ascii_lowercase, k=14)) + "@" + domain
    try:
        with smtplib.SMTP(host, 25, timeout=8) as server:
            server.helo(socket.getfqdn())
            real = _rcpt(server, address)
            server.rset()
            fake = _rcpt(server, junk)
    except (OSError, smtplib.SMTPException):
        return "unknown"
    if real == 250 and fake == 250:
        return "catch_all"
    return "accepted" if real == 250 else "rejected"


def check(address: str, probe: bool = None) -> dict:
    probe = VERIFY_SMTP if probe is None else probe
    host = mx_host(address.split("@")[1])
    if host is None:
        return {"address": address, "mx": None, "smtp": "not_probed", "verdict": "dns_error"}
    if host == "":
        return {"address": address, "mx": False, "smtp": "not_probed", "verdict": "invalid"}
    if not probe:
        return {"address": address, "mx": True, "smtp": "not_probed", "verdict": "unchecked"}
    smtp = smtp_probe(address, host)
    verdict = {"accepted": "likely_valid", "rejected": "invalid", "catch_all": "risky"}.get(smtp, "unchecked")
    return {"address": address, "mx": True, "smtp": smtp, "verdict": verdict}


def check_founder(name: str, domain: str, probe: bool = None) -> list:
    addresses = candidates(name, domain)
    with ThreadPoolExecutor(max_workers=4) as pool:
        return list(pool.map(lambda a: check(a, probe), addresses))
