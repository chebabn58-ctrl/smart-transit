
CREATE TABLE IF NOT EXISTS bookings (

    ticket_id UUID PRIMARY KEY,

    passenger_name VARCHAR(255) NOT NULL,

    departure VARCHAR(255) NOT NULL,

    destination VARCHAR(255) NOT NULL,

    status VARCHAR(10) NOT NULL DEFAULT 'UNUSED',

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    validated_at TIMESTAMPTZ NULL,

    CONSTRAINT check_booking_status
        CHECK (status IN ('UNUSED', 'USED')),

    CONSTRAINT check_validation_date
        CHECK (
            (status = 'UNUSED' AND validated_at IS NULL)
            OR
            (status = 'USED' AND validated_at IS NOT NULL)
        )
);
