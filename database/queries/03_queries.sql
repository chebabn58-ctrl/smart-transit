
-- Toutes les réservations
SELECT * FROM bookings;

-- Tickets non utilisés
SELECT * FROM bookings
WHERE status = 'UNUSED';

-- Tickets utilisés
SELECT * FROM bookings
WHERE status = 'USED';

-- Nombre total de tickets
SELECT COUNT(*) FROM bookings;

-- Nombre de tickets utilisés
SELECT COUNT(*) FROM bookings
WHERE status = 'USED';

-- Nombre de tickets non utilisés
SELECT COUNT(*) FROM bookings
WHERE status = 'UNUSED';
