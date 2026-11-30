
INSERT INTO bookings (
    ticket_id,
    passenger_name,
    departure,
    destination
)
VALUES
(
    '550e8400-e29b-41d4-a716-446655440000',
    'Sara',
    'Bouira',
    'Alger'
),
(
    '550e8400-e29b-41d4-a716-446655440001',
    'Lina',
    'Bouira',
    'Tizi Ouzou'
)
ON CONFLICT (ticket_id) DO NOTHING;
