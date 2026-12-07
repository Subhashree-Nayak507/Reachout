import os
import sys
import tempfile
from pathlib import Path

os.environ["REACHOUT_STORAGE"] = tempfile.mkdtemp()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

import main
from services import cv_parser, verifier

ABOUT = "I build APIs with Python, FastAPI and React. Interested in ai, fintech and open source."

@pytest.fixture()
def client():
    return TestClient(main.app)


@pytest.fixture()
def person(client):
    client.post("/api/profile", data={"name": "Test User", "about": ABOUT})
    top = client.get("/api/matches").json()[0]
    return top["person_id"]


def test_errors_before_profile(client):
    assert client.get("/api/matches").status_code == 400
    assert client.post("/api/profile", data={}).status_code == 400


def test_profile_and_ranking(client):
    res = client.post("/api/profile", data={"name": "Test User", "about": ABOUT})
    assert res.status_code == 200 and "python" in res.json()["skills"]
    rows = client.get("/api/matches").json()
    assert len(rows) > 50
    assert rows[0]["score"] >= rows[-1]["score"]
    assert all(r["reason"] for r in rows)


def test_backend_is_not_invented(client):
    profile = client.post("/api/profile", data={"name": "A", "about": "I write python and react."}).json()
    assert "backend" not in profile["skills"]


def test_filters(client, person):
    assert all("fintech" in r["tags"] for r in client.get("/api/matches?tag=fintech").json())
    assert all("razorpay" in r["company"].lower() for r in client.get("/api/matches?q=razorpay").json())


def test_opening_a_person_does_not_touch_the_tracker(client, person):
    client.get(f"/api/people/{person}")
    client.post(f"/api/people/{person}/draft", json={})
    assert client.get("/api/outreach").json() == []


def test_edited_draft_is_kept(client, person):
    draft = client.post(f"/api/people/{person}/draft", json={}).json()
    assert draft["subject"] and draft["saved"] is False
    client.put(f"/api/people/{person}/draft", json={"subject": "Hello", "body": "My edited text"})
    again = client.post(f"/api/people/{person}/draft", json={}).json()
    assert again == {"subject": "Hello", "body": "My edited text", "saved": True}
    fresh = client.post(f"/api/people/{person}/draft", json={"fresh": True}).json()
    assert fresh["saved"] is False and fresh["body"] != "My edited text"


def test_send_and_track(client, person):
    sent = client.post(f"/api/people/{person}/send", json={"subject": "S", "body": "B"}).json()
    assert sent["ok"]
    assert client.patch(f"/api/people/{person}/status", json={"status": "replied"}).status_code == 200
    client.patch(f"/api/people/{person}/status", json={"status": "replied"})   # same status again
    rows = client.get("/api/outreach").json()
    assert rows[0]["status"] == "replied"
    assert [h["status"] for h in rows[0]["history"]] == ["test_sent", "replied"]


def test_status_needs_a_saved_draft(client, person):
    assert client.patch(f"/api/people/{person}/status", json={"status": "replied"}).status_code == 404
    assert client.patch(f"/api/people/{person}/status", json={"status": "nope"}).status_code == 400


def test_sessions_are_separate():
    a, b = TestClient(main.app), TestClient(main.app)
    a.post("/api/profile", data={"name": "Only A", "about": ABOUT})
    assert a.get("/api/profile").json()["name"] == "Only A"
    assert b.get("/api/profile").json() == {}


def test_unknown_person(client, person):
    assert client.get("/api/people/nobody").status_code == 404


def test_email_candidates():
    assert verifier.candidates("Kailash Nadh", "zerodha.com")[:2] == ["kailash@zerodha.com", "kailash.nadh@zerodha.com"]
    assert len(set(verifier.candidates("Madonna", "x.com"))) == len(verifier.candidates("Madonna", "x.com"))


def test_cv_parser_on_sample_text():
    text = ("JANE DOE\njane@x.com | github.com/jane\nEDUCATION\nXYZ University — B.Tech CS, Pune 2022 – 2026\n"
            "EXPERIENCE\nBackend Intern — Acme, Pune 2025\nPROJECTS\nShopBot — Chat Assistant | GitHub\n"
            "Python · FastAPI · Redis\n● Built a bot that cut response time by 40% for shoppers.\n")
    p = cv_parser.build_profile(text)
    assert p["name"] == "Jane Doe" and p["github"] == "github.com/jane"
    assert p["experience"][0]["company"] == "Acme"
    assert p["projects"][0]["metric"] == "cut response time by 40% for shoppers"
