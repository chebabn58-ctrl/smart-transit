# Student 2 — Database & Storage

## 1. Introduction

The Database and Storage component manages the booking information of the Smart Transit application.

The initial in-memory storage was replaced with PostgreSQL to ensure persistent data storage.

## 2. Technologies

- PostgreSQL 16
- Docker
- Python
- FastAPI
- Psycopg
- SQL

## 3. Database Architecture

Database: smart_transit

Table: bookings

The bookings table stores:
- Ticket ID
- Passenger name
- Departure
- Destination
- Status
- Creation date
- Validation date

## 4. Database Constraints

- Primary Key
- NOT NULL
- CHECK constraints
- Default values

## 5. Python Integration

The Booking API connects to PostgreSQL using Psycopg.

The connection is configured through DATABASE_URL.

## 6. Atomic Ticket Validation

A conditional SQL UPDATE ensures that a ticket can only be validated when its status is UNUSED.

This prevents duplicate ticket usage.

## 7. Docker Persistence

PostgreSQL runs inside a Docker container.

A named Docker volume is used to preserve database files after container recreation.

## 8. Testing

- Database connection
- Booking creation
- Booking retrieval
- QR code generation
- Ticket validation
- Duplicate validation rejection
- Database integrity
- Data persistence

## 9. Kubernetes Storage

PostgreSQL persistent storage is integrated in collaboration with Student 5.

## 10. Conclusion

The integration of PostgreSQL and Docker provides persistent and reliable storage for Smart Transit booking information.