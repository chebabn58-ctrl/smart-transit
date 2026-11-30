
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from uuid import uuid4, UUID
from datetime import datetime, timezone
import qrcode
from io import BytesIO
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from database import get_connection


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


class BookingRequest(BaseModel):
    passenger_name: str = Field(min_length=1)
    departure: str = Field(min_length=1)
    destination: str = Field(min_length=1)


def parse_ticket_id(ticket_id: str):
    try:
        return UUID(ticket_id)
    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )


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


# Create a booking
@app.post("/bookings", status_code=201)
def create_booking(request: BookingRequest):

    ticket_id = uuid4()

    with get_connection() as conn:
        booking = conn.execute(
            """
            INSERT INTO bookings (
                ticket_id,
                passenger_name,
                departure,
                destination,
                status
            )
            VALUES (%s, %s, %s, %s, 'UNUSED')
            RETURNING *
            """,
            (
                ticket_id,
                request.passenger_name,
                request.departure,
                request.destination
            )
        ).fetchone()

    return booking


# Display all bookings
@app.get("/bookings")
def get_bookings():

    with get_connection() as conn:
        bookings = conn.execute(
            """
            SELECT *
            FROM bookings
            ORDER BY created_at DESC
            """
        ).fetchall()

    return bookings


# Search for a ticket
@app.get("/bookings/{ticket_id}")
def get_booking(ticket_id: str):

    ticket_uuid = parse_ticket_id(ticket_id)

    with get_connection() as conn:
        booking = conn.execute(
            """
            SELECT *
            FROM bookings
            WHERE ticket_id = %s
            """,
            (ticket_uuid,)
        ).fetchone()

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return booking


# Generate the ticket QR code
@app.get("/bookings/{ticket_id}/qr")
def generate_qr(ticket_id: str):

    ticket_uuid = parse_ticket_id(ticket_id)

    with get_connection() as conn:
        booking = conn.execute(
            """
            SELECT ticket_id
            FROM bookings
            WHERE ticket_id = %s
            """,
            (ticket_uuid,)
        ).fetchone()

    if booking is None:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    qr_image = qrcode.make(str(booking["ticket_id"]))

    buffer = BytesIO()
    qr_image.save(buffer, format="PNG")
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="image/png"
    )


# Mark a ticket as used
@app.post("/bookings/{ticket_id}/use")
def use_ticket(ticket_id: str):

    ticket_uuid = parse_ticket_id(ticket_id)
    now = datetime.now(timezone.utc)

    # Update only if the ticket is still UNUSED.
    # This prevents two simultaneous validations.
    with get_connection() as conn:
        booking = conn.execute(
            """
            UPDATE bookings
            SET status = 'USED',
                validated_at = %s
            WHERE ticket_id = %s
              AND status = 'UNUSED'
            RETURNING *
            """,
            (now, ticket_uuid)
        ).fetchone()

        if booking is None:
            existing_booking = conn.execute(
                """
                SELECT status
                FROM bookings
                WHERE ticket_id = %s
                """,
                (ticket_uuid,)
            ).fetchone()

            if existing_booking is None:
                raise HTTPException(
                    status_code=404,
                    detail="Ticket not found"
                )

            raise HTTPException(
                status_code=409,
                detail="Ticket already used"
            )

    return {
        "message": "Ticket validated successfully",
        "ticket_id": str(booking["ticket_id"]),
        "status": booking["status"],
        "validated_at": booking["validated_at"]
    }


