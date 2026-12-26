import pytest
from fastapi.testclient import TestClient

from app.main import app
from app import seed


@pytest.fixture(scope="session")
def client():
    seed.main()  # dialects + community sites + welcome lesson
    return TestClient(app)


@pytest.fixture(scope="session")
def dialect_id(client):
    return client.get("/api/dialects").json()[0]["id"]


BOOTSTRAP = {"X-API-Key": "test-bootstrap-key"}


def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_dialects_listed(client):
    dialects = client.get("/api/dialects").json()
    names = {d["name"] for d in dialects}
    assert {"Evazi", "Lari", "Achomi (general)"} <= names


def test_community_sites(client):
    sites = client.get("/api/community-sites").json()
    assert len(sites) >= 5
    assert all("latitude" in s and "longitude" in s for s in sites)


def test_word_search_and_compare(client, dialect_id):
    # seed placeholder lexeme
    r = client.post("/api/words", json={
        "lemma": "testword", "dialect_id": dialect_id,
        "persian_gloss": "تست", "english_gloss": "test",
    })
    assert r.status_code == 201
    wid = r.json()["id"]
    res = client.get("/api/words", params={"q": "testword"}).json()
    assert any(w["id"] == wid for w in res)
    comp = client.get("/api/words/compare", params={"lemma": "testword"}).json()
    assert any(w["id"] == wid for w in comp)


def test_contribution_review_flow(client, dialect_id):
    # anonymous submit
    r = client.post("/api/contributions", json={
        "type": "word",
        "payload": {"lemma": "reviewme", "dialect_id": dialect_id, "english_gloss": "x"},
    })
    assert r.status_code == 201
    cid = r.json()["id"]
    assert r.json()["status"] == "pending"

    # review without key -> 401
    assert client.post(f"/api/contributions/{cid}/review", json={"status": "approved"}).status_code == 401
    # review with bootstrap key -> 200 and lexeme materialized unverified
    r = client.post(f"/api/contributions/{cid}/review", json={"status": "approved"}, headers=BOOTSTRAP)
    assert r.status_code == 200
    words = client.get("/api/words", params={"q": "reviewme"}).json()
    assert len(words) == 1 and words[0]["verified"] is False


def test_contributor_token_attributes_submission(client):
    r = client.post("/api/contributors", json={"handle": "tokentest"})
    assert r.status_code == 201
    token = r.json()["api_token"]
    assert token
    r2 = client.post("/api/contributions", json={
        "type": "word", "payload": {"lemma": "attr", "dialect_id": 1},
    }, headers={"Authorization": f"Bearer {token}"})
    assert r2.json()["submitted_by_id"] == r.json()["id"]


def test_reviewer_accounts(client):
    # reviewer token cannot mint reviewers
    r = client.post("/api/reviewers", json={"handle": "rev1"}, headers=BOOTSTRAP)
    assert r.status_code == 201
    rev_token = r.json()["api_token"]
    assert client.post("/api/reviewers", json={"handle": "rev2"},
                       headers={"X-API-Key": rev_token}).status_code == 403
    # but reviewer token CAN approve contributions
    r2 = client.post("/api/contributions", json={"type": "other", "payload": {}})
    cid = r2.json()["id"]
    assert client.post(f"/api/contributions/{cid}/review",
                       json={"status": "rejected"},
                       headers={"X-API-Key": rev_token}).status_code == 200


def test_import_lexemes_csv(client, dialect_id):
    csv_data = (
        "lemma,dialect,english_gloss,persian_gloss,source,verified\n"
        f"importedword,Lari,imported,وارد شده,test-import,true\n"
        "nosource,Lari,,, ,false\n"
    )
    # anonymous: verified forced false, row without source skipped
    r = client.post("/api/import/lexemes",
                    files={"file": ("d.csv", csv_data, "text/csv")})
    body = r.json()
    assert body["created"] == 1 and body["skipped"] == 1
    words = client.get("/api/words", params={"q": "importedword"}).json()
    assert words[0]["verified"] is False
    # with key: verified honored
    r2 = client.post("/api/import/lexemes",
                     files={"file": ("d2.csv", csv_data, "text/csv")},
                     headers=BOOTSTRAP)
    assert r2.json()["updated"] == 1
    words2 = client.get("/api/words", params={"q": "importedword"}).json()
    assert words2[0]["verified"] is True


def test_recording_consent_gating(client):
    # public without consent -> 400
    r = client.post("/api/recordings", json={
        "title": "bad", "access_level": "public", "consent_status": "pending",
    })
    assert r.status_code == 400
    # private pending is fine to register
    r2 = client.post("/api/recordings", json={
        "title": "ok", "access_level": "private", "consent_status": "pending",
    })
    assert r2.status_code == 201
    # but it must not appear in public listing
    listing = client.get("/api/recordings").json()
    assert all(x["id"] != r2.json()["id"] for x in listing)


def test_stats(client):
    s = client.get("/api/stats").json()
    assert s["dialects"] >= 7 and s["lexemes"] >= 1


def test_translate_lookup(client):
    r = client.post("/api/ai/translate", json={"text": "testword", "target": "en"})
    assert r.status_code == 200
    assert r.json()["exact_match"]["english_gloss"] == "test"
