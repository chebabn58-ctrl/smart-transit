
// Adresses des deux API
const BOOKING_API = "http://localhost:8001";
const VALIDATION_API = "http://localhost:8002";

// Protection des textes affiches
function escapeHTML(value) {
    const div = document.createElement("div");
    div.textContent = String(value);
    return div.innerHTML;
}

// Navigation entre les pages
function showPage(pageId) {

    document.querySelectorAll(".page").forEach(page => {
        page.classList.remove("active");
    });

    document.getElementById(pageId)
        .classList.add("active");

    document.querySelectorAll(".sidebar nav button")
        .forEach(button => {
            button.classList.toggle(
                "active",
                button.getAttribute("onclick") ===
                `showPage('${pageId}')`
            );
        });

    if (pageId === "dashboard") {
        loadStats();
    }

    if (pageId === "tickets") {
        loadTickets();
    }
}

// Afficher les statistiques
async function loadStats() {

    try {
        const response = await fetch(
            `${BOOKING_API}/bookings`
        );

        if (!response.ok) {
            throw new Error("API indisponible");
        }

        const tickets = await response.json();

        document.getElementById("totalTickets")
            .textContent = tickets.length;

        document.getElementById("unusedTickets")
            .textContent = tickets.filter(
                t => t.status === "UNUSED"
            ).length;

        document.getElementById("usedTickets")
            .textContent = tickets.filter(
                t => t.status === "USED"
            ).length;

    } catch (error) {
        ["totalTickets", "unusedTickets", "usedTickets"]
            .forEach(id => {
                document.getElementById(id)
                    .textContent = "—";
            });
        console.error(error);
    }
}

// Creer une reservation
document.getElementById("bookingForm")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const result = document.getElementById(
            "bookingResult"
        );

        const button = this.querySelector("button");
        button.disabled = true;

        const booking = {
            passenger_name: document.getElementById(
                "passengerName"
            ).value.trim(),

            departure: document.getElementById(
                "departure"
            ).value.trim(),

            destination: document.getElementById(
                "destination"
            ).value.trim()
        };

        try {
            const response = await fetch(
                `${BOOKING_API}/bookings`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(booking)
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error("Reservation impossible");
            }

            const id = encodeURIComponent(data.ticket_id);

            result.innerHTML = `
                <div class="success">
                    <h3>✓ Reservation reussie !</h3>
                    <p>Passager :
                        ${escapeHTML(data.passenger_name)}
                    </p>
                    <p>Trajet :
                        ${escapeHTML(data.departure)}
                        →
                        ${escapeHTML(data.destination)}
                    </p>
                    <img src="${BOOKING_API}/bookings/${id}/qr"
                         alt="QR code du ticket">
                    <p class="ticket-id">
                        ${escapeHTML(data.ticket_id)}
                    </p>
                    <br>
                    <button class="primary-btn"
                        onclick="showPage('tickets')">
                        Voir mes tickets
                    </button>
                </div>
            `;

            this.reset();
            loadStats();

        } catch (error) {
            result.innerHTML = `
                <div class="error">
                    Impossible de creer la reservation.
                    Verifiez le serveur Booking API.
                </div>
            `;
        } finally {
            button.disabled = false;
        }
    });

// Afficher tous les tickets
async function loadTickets() {

    const container = document.getElementById(
        "ticketsList"
    );

    container.textContent = "Chargement...";

    try {
        const response = await fetch(
            `${BOOKING_API}/bookings`
        );

        if (!response.ok) {
            throw new Error("API indisponible");
        }

        const tickets = await response.json();

        container.innerHTML = "";

        if (tickets.length === 0) {
            container.textContent =
                "Aucune reservation disponible.";
            return;
        }

        tickets.forEach(ticket => {

            const used = ticket.status === "USED";
            const id = encodeURIComponent(ticket.ticket_id);

            const card = document.createElement("div");
            card.className = "ticket-card";

            card.innerHTML = `
                <h3>Ticket de transport</h3>

                <span class="status ${used ? "used" : "unused"}">
                    ${used ? "UTILISE" : "DISPONIBLE"}
                </span>

                <p><strong>Passager :</strong>
                    ${escapeHTML(ticket.passenger_name)}
                </p>

                <p><strong>Depart :</strong>
                    ${escapeHTML(ticket.departure)}
                </p>

                <p><strong>Destination :</strong>
                    ${escapeHTML(ticket.destination)}
                </p>

                <img src="${BOOKING_API}/bookings/${id}/qr"
                     alt="QR code du ticket">

                <p class="ticket-id">
                    ${escapeHTML(ticket.ticket_id)}
                </p>
            `;

            const button = document.createElement("button");
            button.className = "primary-btn";
            button.textContent = "Verifier ce ticket";

            button.onclick = () => {
                showPage("validation");
                document.getElementById("ticketId")
                    .value = ticket.ticket_id;
            };

            card.appendChild(button);
            container.appendChild(card);
        });

    } catch (error) {
        container.innerHTML = `
            <div class="error">
                Impossible de charger les tickets.
            </div>
        `;
    }
}

// Valider un ticket
document.getElementById("validationForm")
    .addEventListener("submit", async function(event) {

        event.preventDefault();

        const ticketId = document.getElementById(
            "ticketId"
        ).value.trim();

        const result = document.getElementById(
            "validationResult"
        );

        const button = this.querySelector("button");
        button.disabled = true;

        try {
            const response = await fetch(
                `${VALIDATION_API}/validate`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        ticket_id: ticketId
                    })
                }
            );

            if (response.ok) {

                result.innerHTML = `
                    <div class="success">
                        <h3>✓ Ticket valide</h3>
                        <p>Le passager peut voyager.</p>
                        <p>Statut : USED</p>
                    </div>
                `;

            } else if (response.status === 409) {

                result.innerHTML = `
                    <div class="error">
                        <h3>✗ Ticket refuse</h3>
                        <p>Ce ticket a deja ete utilise.</p>
                    </div>
                `;

            } else if (response.status === 404) {

                result.innerHTML = `
                    <div class="error">
                        <h3>✗ Ticket introuvable</h3>
                        <p>Ce ticket n'existe pas.</p>
                    </div>
                `;

            } else {
                throw new Error("Erreur du service");
            }

            loadStats();

        } catch (error) {
            result.innerHTML = `
                <div class="error">
                    Service de validation indisponible.
                </div>
            `;
        } finally {
            button.disabled = false;
        }
    });

// Initialisation
showPage("dashboard");
