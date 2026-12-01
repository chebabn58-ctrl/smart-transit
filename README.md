
# Smart Transit and QR Ticketing System

## 1. Project Description

This project is a distributed public transportation
ticketing system that allows passengers to create
bookings, generate QR tickets and validate tickets.

## 2. Main Features

- Create passenger bookings.
- Generate unique ticket identifiers.
- Generate QR codes in PNG format.
- Retrieve booking information.
- Validate tickets.
- Prevent duplicate ticket usage.
- Reject nonexistent tickets.

## 3. Technologies

- Python 3.13
- FastAPI
- Uvicorn
- QRCode
- Pillow
- Requests
- PostgreSQL (planned integration)
- Docker and Docker Compose (planned)
- Jenkins (planned)
- Kubernetes (planned)

## 4. Architecture

Passenger -> Booking API (port 8000)

Controller -> Validation Service (port 8001)
           -> Booking API (HTTP communication)

PostgreSQL will be integrated for persistent storage.

## 5. Project Structure

    smart-transit/
    |-- booking-api/
    |   |-- main.py
    |   |-- requirements.txt
    |-- validation-service/
    |   |-- main.py
    |   |-- requirements.txt
    |-- .gitignore
    |-- README.md

## 6. Installation

Create and activate a Python virtual environment:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r booking-api/requirements.txt
    pip install -r validation-service/requirements.txt

## 7. Running the Application

Terminal 1 - Booking API:

    cd booking-api
    python -m uvicorn main:app --port 8000

Terminal 2 - Validation Service:

    cd validation-service
    python -m uvicorn main:app --port 8001

Activate the virtual environment in both terminals.

## 8. API Documentation

Booking API:
http://localhost:8000/docs

Validation Service:
http://localhost:8001/docs

## 9. API Endpoints

### Booking API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Welcome message |
| GET | /health | Health check |
| POST | /bookings | Create booking |
| GET | /bookings | List bookings |
| GET | /bookings/{ticket_id} | Retrieve ticket |
| GET | /bookings/{ticket_id}/qr | Generate QR code |
| POST | /bookings/{ticket_id}/use | Mark ticket as used |

### Validation Service

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Welcome message |
| GET | /health | Health check |
| POST | /validate | Validate ticket |

## 10. Functional Test Results

| Test | Expected result | Status |
|------|-----------------|--------|
| Create booking | 201 Created | Passed |
| Generate QR code | 200 OK | Passed |
| Service communication | 200 OK | Passed |
| First ticket validation | 200 OK | Passed |
| Duplicate validation | 409 Conflict | Passed |
| Unknown ticket | 404 Not Found | Passed |

## 11. Configuration

The Validation Service uses the environment variable:

    BOOKING_API_URL

Default local value:

    http://127.0.0.1:8000

This variable must be configured for Docker
and Kubernetes deployments.

## 12. Team Responsibilities

Student 1:
- Booking API development.
- QR code generation.
- Validation Service development.
- HTTP communication between services.
- Manual functional testing.

Student 2:
- PostgreSQL integration.
- Persistent storage.
- Database management.
- Atomic ticket validation.

Student 3:
- Dockerfiles.
- Docker Compose.
- Container networking.

Student 4:
- Automated tests.
- Jenkins CI/CD pipeline.
- Docker image tagging and registry.

Student 5:
- Kubernetes deployment.
- Scaling and recovery.
- Monitoring.

## 13. Current Project Status

The two application services are functional
and have been manually tested using Swagger.

Data is currently stored in memory and is lost
when the Booking API restarts.

PostgreSQL integration is required before
scaling the Booking API to multiple replicas.

Docker, Jenkins and Kubernetes integration
will be completed by the other team members.


## 14. Web User Interface

A responsive web interface has been developed
using HTML, CSS and JavaScript.

### Features

- Passenger booking form.
- QR ticket generation and display.
- Ticket listing.
- Ticket validation.
- Duplicate ticket rejection.
- Dashboard with real-time ticket statistics.

### Frontend Structure

    frontend/
    |-- index.html
    |-- style.css
    |-- script.js

### Running the Frontend

Open a third terminal from the project root:

    cd frontend
    python -m http.server 3000

Open the following URL:

    http://localhost:3000

Both backend services must be running.

### Application Ports

- Frontend: 3000
- Booking API: 8000
- Validation Service: 8001

CORS middleware is configured in both APIs
to allow frontend communication.

### Current Limitations

The interface is intended for demonstration.
Authentication and role-based access control
are not implemented.

Ticket validation uses the ticket identifier.
Data persistence requires PostgreSQL integration.

## CI/CD with Jenkins

The pipeline is defined in the `Jenkinsfile` at the root of the repository. It tests, builds and deploys the three application images (booking-api, validation-service, frontend) to Kubernetes.

### Pipeline stages

| # | Stage | What it does |
|---|-------|--------------|
| 1 | Checkout | Gets the code from GitHub (`checkout scm`) |
| 2 | Build | Creates a Python virtual environment and installs the dependencies of both services and pytest |
| 3 | Test | Runs the pytest suites of booking-api and validation-service; JUnit reports are shown in Jenkins |
| 4 | Build Docker Images | Builds the three Docker images |
| 5 | Tag Images | Tags the images `<build number>-<git short commit>` (for example `3-d56dafa`) |
| 6 | Push Images | Logs in to Docker Hub and pushes the three tagged images |
| 7 | Deploy to Kubernetes | `kubectl apply -f k8s/`, then `kubectl set image` with the new tag, then `kubectl rollout status` waits until the new pods are ready |

If a stage fails, the next stages are skipped: a failing test means nothing is built, pushed or deployed.

### Trigger

Jenkins checks the GitHub repository every ~2 minutes (`pollSCM`) and starts a build when `main` has changed (a push or a merged pull request). `githubPush()` is also declared, so a GitHub webhook can trigger the build instantly when Jenkins is reachable from the internet.

### Images and versions

Images are published on Docker Hub: `meriemtouil/transit-booking`, `meriemtouil/transit-validation` and `meriemtouil/transit-frontend`. Every build gets a unique version tag (build number + commit), not only `latest`, so any version can be redeployed or rolled back.

### Credentials (never stored in the repository)

- `dockerhub-creds`: Docker Hub username and access token (Jenkins credential).
- `kubeconfig`: secret file used by `kubectl` (Jenkins credential).
- The database password is created once directly in the cluster:
  `kubectl create secret generic transit-secret -n transit --from-literal=POSTGRES_PASSWORD=<password>`

### Jenkins setup

Jenkins runs in a Docker container (with Python 3, the Docker CLI and kubectl; the host Docker socket is mounted) on `http://localhost:8082`. The job `smart-transit-pipeline` uses "Pipeline script from SCM": Git, branch `*/main`, script path `Jenkinsfile`.

### Demonstrated scenarios

- Successful run: all 7 stages green, new version deployed.
- Failing test: stage 3 fails, stages 4 to 7 are skipped, the deployed version does not change.
- Code change: a merged change produces a new image tag and the running application is updated.