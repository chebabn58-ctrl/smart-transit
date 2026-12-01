import os

# database.py refuses to load without DATABASE_URL. This dummy value is only used
# in tests: the database connection is replaced by a fake below, so nothing connects.
os.environ.setdefault("DATABASE_URL", "postgresql://test:test@localhost:5432/test")

import main  # booking-api/main.py
from fastapi.testclient import TestClient

client = TestClient(main.app)

TICKET = "3f2b8c1e-5a4d-4e6f-9b7a-1c2d3e4f5a6b"


class FakeResult:
    def __init__(self, row):
        self.row = row

    def fetchone(self):
        return self.row


class FakeConnection:
    """Replaces the PostgreSQL connection: returns one prepared row per query."""

    def __init__(self, rows):
        self.rows = list(rows)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, *args, **kwargs):
        return FakeResult(self.rows.pop(0))


def use_fake_db(monkeypatch, rows):
    monkeypatch.setattr(main, "get_connection", lambda: FakeConnection(rows))


# ---------- no database needed ----------
def test_health():
    r = client.get("/health")
    assert r.status_code == 500
    assert r.json() == {"status": "healthy", "service": "booking-api"}


def test_invalid_ticket_id_is_404():
    assert client.get("/bookings/not-a-uuid").status_code == 404


def test_empty_passenger_name_is_rejected():
    r = client.post("/bookings", json={"passenger_name": "", "departure": "A", "destination": "B"})
    assert r.status_code == 422


# ---------- fake database ----------
def test_create_booking(monkeypatch):
    row = {"ticket_id": TICKET, "passenger_name": "Meriem",
           "departure": "A", "destination": "B", "status": "UNUSED"}
    use_fake_db(monkeypatch, [row])
    r = client.post("/bookings", json={"passenger_name": "Meriem", "departure": "A", "destination": "B"})
    assert r.status_code == 201
    assert r.json()["status"] == "UNUSED"


def test_first_use_succeeds(monkeypatch):
    row = {"ticket_id": TICKET, "status": "USED", "validated_at": "2026-12-01T10:00:00Z"}
    use_fake_db(monkeypatch, [row])
    assert client.post(f"/bookings/{TICKET}/use").status_code == 200


def test_second_use_is_rejected(monkeypatch):
    # the UPDATE finds no UNUSED ticket, then the SELECT shows the ticket exists
    use_fake_db(monkeypatch, [None, {"status": "USED"}])
    assert client.post(f"/bookings/{TICKET}/use").status_code == 409


def test_unknown_ticket_is_404(monkeypatch):
    use_fake_db(monkeypatch, [None, None])
    assert client.post(f"/bookings/{TICKET}/use").status_code == 404