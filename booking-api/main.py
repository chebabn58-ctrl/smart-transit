
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from uuid import uuid4
from datetime import datetime, timezone
import qrcode
from io import BytesIO
from fastapi.responses import StreamingResponse
from threading import Lock
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Smart Transit - Booking API",
    description="Passenger booking and QR ticket generation",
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
# Stockage temporaire des reservations
bookings = {}
booking_lock = Lock()


# Modele de reservation
class BookingRequest(BaseModel):
    passenger_name: str = Field(min_length=1)
    departure: str = Field(min_length=1)
    destination: str = Field(min_length=1)


@app.get("/")
def home():
    return {
        "message": "Welcome to Smart Transit Booking API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "booking-api"
    }


# Creer une reservation
@app.post("/bookings", status_code=201)
def create_booking(request: BookingRequest):

    ticket_id = str(uuid4())

    booking = {
        "ticket_id": ticket_id,
        "passenger_name": request.passenger_name,
        "departure": request.departure,
        "destination": request.destination,
        "status": "UNUSED",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    bookings[ticket_id] = booking

    return booking


# Afficher toutes les reservations
@app.get("/bookings")
def get_bookings():
    return list(bookings.values())


# Rechercher un ticket
@app.get("/bookings/{ticket_id}")
def get_booking(ticket_id: str):

    if ticket_id not in bookings:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return bookings[ticket_id]


# Generer le QR code du ticket
@app.get("/bookings/{ticket_id}/qr")
def generate_qr(ticket_id: str):

    if ticket_id not in bookings:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    # Creer le QR code
    qr_image = qrcode.make(ticket_id)

    # Convertir le QR code en image PNG
    buffer = BytesIO()
    qr_image.save(buffer, format="PNG")
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="image/png"
    )


# Marquer un ticket comme utilise
@app.post("/bookings/{ticket_id}/use")
def use_ticket(ticket_id: str):

    with booking_lock:

        if ticket_id not in bookings:
            raise HTTPException(
                status_code=404,
                detail="Ticket not found"
            )

        booking = bookings[ticket_id]

        if booking["status"] == "USED":
            raise HTTPException(
                status_code=409,
                detail="Ticket already used"
            )

        booking["status"] = "USED"

        booking["validated_at"] = (
            datetime.now(timezone.utc).isoformat()
        )

        return {
            "message": "Ticket validated successfully",
            "ticket_id": ticket_id,
            "status": "USED",
            "validated_at": booking["validated_at"]
        }

