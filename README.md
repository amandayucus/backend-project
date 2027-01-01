# Task Manager API

Flask API for users, events, and bookings, with JWT authentication.
Bookings are owned by the authenticated user; the owner is always taken
from the token, never from client-supplied JSON.

## Run with Docker Compose

This is the easiest way to run the full stack: the Flask app (Gunicorn)
plus Postgres, wired together by `docker-compose.yml`.

### 1. Create your .env file

Copy the example file and fill in your own values:

    cp .env.example .env

Then edit `.env` and replace the placeholders:

- `JWT_SECRET_KEY`: a long random secret used to sign tokens
- `SECRET_KEY`: a separate long random secret for Flask itself
- `POSTGRES_PASSWORD`: password for the Postgres user
- `POSTGRES_USER` and `POSTGRES_DB`: default to `taskmanager`
- `PORT`: port the app listens on inside the container (default `8000`)

You do not set `DATABASE_URL` yourself. Compose builds it from the
`POSTGRES_*` values and points it at the `db` service.

`.env` is gitignored. Never commit real secrets, and never put real
secret values in this README.

### 2. Build and start the stack

    docker compose up --build

Leave that running and use a second terminal for the next steps.
The app is published on host port 8001, which forwards to port 8000
inside the container, so from your machine the API is at
`http://localhost:8001`.

Check both services are up, with `db` showing `(healthy)`:

    docker compose ps

### 3. Run migrations in the container

A fresh Postgres database has no tables yet. Create them by running
Flask-Migrate inside the `web` container:

    docker compose exec web flask --app "taskmanager:create_app('production')" db upgrade

The `'production'` matters: without it the app defaults to the
development config, which uses a local SQLite file instead of Postgres.
You should see Alembic report `Context impl PostgresqlImpl`.

### 4. Verify the app

Health check:

    curl -i http://localhost:8001/health

Expect `200` with `{"status":"ok"}`.

Register a user:

    curl -i -X POST http://localhost:8001/auth/register \
      -H "Content-Type: application/json" \
      -d '{"email": "compose-user@example.com", "password": "Password123!"}'

Log in and capture the token into a shell variable:

    TOKEN=$(curl -s -X POST http://localhost:8001/auth/login \
      -H "Content-Type: application/json" \
      -d '{"email": "compose-user@example.com", "password": "Password123!"}' \
      | python3 -c "import sys, json; print(json.load(sys.stdin)['access_token'])")

There is currently no `/events` endpoint, so seed one event directly
in Postgres before creating a booking. Note the returned `id`:

    docker compose exec db psql -U taskmanager -d taskmanager -c "
    INSERT INTO events (title, description, date, capacity, created_by, created_at)
    VALUES (
      'Compose Persistence Test Event',
      'Seeded for booking persistence proof',
      NOW() + INTERVAL '7 days',
      50,
      (SELECT id FROM users WHERE email = 'compose-user@example.com'),
      NOW()
    )
    RETURNING id, title, created_by;
    "

Create a booking using that event id (replace `1` if yours differs).
Only `event_id` is sent; the booking owner comes from your token:

    curl -i -X POST http://localhost:8001/bookings \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer $TOKEN" \
      -d '{"event_id": 1}'

Expect `201` with the new booking. Then list your bookings:

    curl -i http://localhost:8001/bookings -H "Authorization: Bearer $TOKEN"

### 5. Shut down, restart, and persistence

    docker compose down
    docker compose up -d

Data survives this restart. Users, events, and bookings live in
Postgres, whose data directory is stored in the `pgdata` named volume.
`docker compose down` removes the containers and network but keeps
named volumes, so after `up -d` you can log in as the same user and
`GET /bookings` still returns the booking you created.

Warning: `docker compose down -v` also deletes the `pgdata` volume.
That wipes the database completely and you would need to re-run
migrations and re-register. Only use `-v` when you want a clean slate.

## Run locally without Docker

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    flask --app taskmanager:create_app db upgrade
    flask --app taskmanager:create_app run

Local runs default to the development config, which uses a local
SQLite database. The Compose stack is the one that uses Postgres.
