
# Smart Transit - Team Handover

## Student 1 - Completed Work

- Booking API using FastAPI.
- Passenger booking creation.
- Unique ticket ID generation.
- QR code generation.
- Validation Service using FastAPI.
- HTTP communication between services.
- Duplicate ticket prevention.
- Manual functional testing with Swagger.
- Requirements files and documentation.

## Student 2 - Database and Storage

Tasks:

- Configure PostgreSQL.
- Create the bookings table.
- Connect Booking API to PostgreSQL.
- Replace the temporary bookings dictionary.
- Store booking and validation dates.
- Preserve the existing API endpoints.
- Use DATABASE_URL as an environment variable.
- Implement atomic ticket validation.
- Test persistence after restarting the API.

The bookings table should contain:

- ticket_id: UUID, primary key
- passenger_name: VARCHAR(255)
- departure: VARCHAR(255)
- destination: VARCHAR(255)
- status: UNUSED or USED
- created_at: TIMESTAMPTZ
- validated_at: TIMESTAMPTZ, nullable

Use an atomic conditional UPDATE to prevent
multiple validations of the same ticket.

## Student 3 - Containerization

Tasks:

- Create booking-api/Dockerfile.
- Create validation-service/Dockerfile.
- Create docker-compose.yml.
- Configure PostgreSQL container.
- Configure persistent database volumes.
- Configure communication between containers.
- Use environment variables.
- Test the complete application.

Service names:

- booking-api
- validation-service
- postgres

Application ports:

- Booking API: 8000
- Validation Service: 8001
- PostgreSQL: 5432

BOOKING_API_URL=http://booking-api:8000

Both APIs must listen on 0.0.0.0 inside containers.

## Student 4 - CI/CD

Tasks:

- Create automated tests.
- Create Jenkinsfile.
- Configure automatic pipeline triggering.
- Build Docker images.
- Tag images using Git commit IDs.
- Push images to a container registry.
- Deploy the application to Kubernetes.
- Demonstrate that failed tests prevent deployment.

Pipeline stages:

1. Checkout
2. Build
3. Test
4. Build Docker Images
5. Tag Images
6. Push Images
7. Deploy

## Student 5 - Kubernetes and Monitoring

Tasks:

- Create Kubernetes manifests.
- Configure Deployments and Services.
- Configure ConfigMaps and Secrets.
- Configure PostgreSQL persistent storage.
- Deploy the application.
- Scale a stateless service to two replicas.
- Demonstrate pod recovery.
- Inspect logs and application status.
- Integrate Kubernetes deployment with Jenkins.

## Important Integration Rules

- Preserve the existing API endpoints.
- Preserve the ticket status values UNUSED and USED.
- Do not commit passwords or credentials.
- Use Git branches and pull requests.
- Each student must commit their own contribution.
- Update README.md after completing each part.

## Current Limitations

Booking data is currently stored in memory.
The application must use PostgreSQL before
scaling the Booking API.

Ticket validation currently accepts the ticket ID
encoded in the QR code through Swagger.
A graphical QR scanner is not implemented.


## Frontend Integration

Student 1 has developed a web interface using
HTML, CSS and JavaScript.

The frontend runs locally on port 3000.

Student 3 should:
- Create a Dockerfile for the frontend.
- Integrate the frontend into Docker Compose.
- Configure browser-accessible API URLs.
- Configure CORS for the deployed frontend.

Student 4 should:
- Include the frontend in the CI/CD pipeline.

Student 5 should:
- Deploy the frontend on Kubernetes.
- Configure access to both backend services.
- Verify communication after deployment.
