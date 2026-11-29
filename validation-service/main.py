
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
import os
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Smart Transit - Validation Service",
    description="QR ticket validation service",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_methods=["*"],
    allow_headers=["*"]
)

BOOKING_API_URL = os.getenv(
    "BOOKING_API_URL",
    "http://127.0.0.1:8000"
)


class ValidationRequest(BaseModel):
    ticket_id: str


@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Transit Validation Service"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "validation-service"
    }


@app.post("/validate")
def validate_ticket(request: ValidationRequest):

    try:
        response = requests.post(
            f"{BOOKING_API_URL}/bookings/{request.ticket_id}/use",
            timeout=5
        )

    except requests.RequestException:
        raise HTTPException(
            status_code=503,
            detail="Booking API unavailable"
        )

    if response.status_code == 404:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    if response.status_code == 409:
        raise HTTPException(
            status_code=409,
            detail="Ticket already used"
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=502,
            detail="Booking API error"
        )

    return response.json()
