import main  # validation-service/main.py
import requests
from fastapi.testclient import TestClient

client = TestClient(main.app)

TICKET = "3f2b8c1e-5a4d-4e6f-9b7a-1c2d3e4f5a6b"


class FakeResponse:
    def __init__(self, status_code, payload=None):
        self.status_code = status_code
        self._payload = payload or {}

    def json(self):
        return self._payload


def booking_api_answers(monkeypatch, response):
    """Replaces the HTTP call to the Booking API with a prepared answer."""
    def fake_post(url, timeout=None):
        assert url.endswith(f"/bookings/{TICKET}/use")
        return response
    monkeypatch.setattr(main.requests, "post", fake_post)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "healthy", "service": "validation-service"}


def test_valid_ticket(monkeypatch):
    payload = {"message": "Ticket validated successfully", "ticket_id": TICKET, "status": "USED"}
    booking_api_answers(monkeypatch, FakeResponse(200, payload))
    r = client.post("/validate", json={"ticket_id": TICKET})
    assert r.status_code == 200
    assert r.json()["status"] == "USED"


def test_duplicate_ticket_is_409(monkeypatch):
    booking_api_answers(monkeypatch, FakeResponse(409))
    assert client.post("/validate", json={"ticket_id": TICKET}).status_code == 409


def test_unknown_ticket_is_404(monkeypatch):
    booking_api_answers(monkeypatch, FakeResponse(404))
    assert client.post("/validate", json={"ticket_id": TICKET}).status_code == 404


def test_booking_api_down_is_503(monkeypatch):
    def fake_post(url, timeout=None):
        raise requests.ConnectionError("booking-api unreachable")
    monkeypatch.setattr(main.requests, "post", fake_post)
    assert client.post("/validate", json={"ticket_id": TICKET}).status_code == 503


def test_unexpected_booking_error_is_502(monkeypatch):
    booking_api_answers(monkeypatch, FakeResponse(500))
    assert client.post("/validate", json={"ticket_id": TICKET}).status_code == 502