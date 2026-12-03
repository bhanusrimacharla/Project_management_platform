# Project Management Platform

A project and task workspace for organizing work and collaborating with a team. Users can register, manage projects and tasks, and review project statistics.

## Stack and architecture

- **Client:** React 19, Vite, React Router, Axios, responsive CSS
- **API:** FastAPI, SQLAlchemy 2, Pydantic, JWT authentication, bcrypt password hashing
- **Database:** MySQL 8 for Docker Compose; SQLite is used for API tests
- **Migrations:** Alembic, applied automatically when the backend container starts
- **Authorization:** A centralized PBAC policy engine in `backend/app/authorization`; policy functions are separate from routers and services

The backend is organized into routers, services, schemas, models, database, core, and authorization modules. The frontend keeps pages, API services, authentication context, and shared styling separate.

## Run with Docker Compose

1. Copy `.env.example` to `.env` and replace the sample passwords and signing key with local values.
2. From the repository root run:

   ```bash
   docker compose up --build
   ```

3. Open the client at <http://localhost:5173>. The API is at <http://localhost:8000> and interactive API docs are at <http://localhost:8000/docs>.

The database data is stored in the `mysql_data` Docker volume. To stop the application, run `docker compose down`. To also remove the database volume, use `docker compose down -v`.

## Local development

### Backend

From `backend`, create and activate a virtual environment, install dependencies, and set `DATABASE_URL` and `SECRET_KEY` (the backend reads `backend/.env` or process environment variables; Compose reads the root `.env`). Use a local MySQL instance or a SQLite URL for local development.

```bash
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

The Vite development server proxies `/api` requests to the backend. In Docker, Nginx provides the same API proxy.

## Configuration

| Variable | Purpose |
| --- | --- |
| `MYSQL_ROOT_PASSWORD` | MySQL root password for Compose |
| `MYSQL_DATABASE` | Database created for the application |
| `MYSQL_USER` | Application database user |
| `MYSQL_PASSWORD` | Application database password |
| `SECRET_KEY` | Secret used to sign JWT access tokens |
| `DATABASE_URL` | Backend SQLAlchemy connection URL; set by Compose for the backend container |
| `ALGORITHM` | JWT signing algorithm; Compose uses HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime; Compose uses 30 minutes |

Use a long random `SECRET_KEY` and do not commit `.env` files.

## Main API routes

All application routes use the `/api` prefix. Protected routes require `Authorization: Bearer <access_token>`.

| Area | Routes |
| --- | --- |
| Authentication | `POST /auth/register`, `POST /auth/login`, `POST /auth/logout`, `GET /auth/me` |
| Projects | `GET/POST /projects/`, `GET/PUT/DELETE /projects/{project_id}` |
| Membership | `GET/POST /projects/{project_id}/members` (add by email), `DELETE /projects/{project_id}/members/{member_id}` |
| Tasks | `GET/POST /projects/{project_id}/tasks`, `GET/PUT/DELETE /tasks/{task_id}` |
| Dashboard | `GET /dashboard/summary` |

Task listings support `search`, `status`, `priority`, `page`, and `page_size`. FastAPI serves the complete OpenAPI schema and Swagger UI at `/openapi.json` and `/docs`.

## PBAC policies

- A project is visible to its owner and its members.
- Only the owner can update or delete a project, or manage its members.
- Project members and the owner can create tasks.
- The task creator or assignee can update a task.
- Only the project owner can delete a task, and only while it is `Todo`.
- Completion requires an assignee and a non-empty title and description.
- Assignees must be active members of the task's project.

These policies are centralized in `backend/app/authorization/policy_engine.py`, with resource-specific rules in the neighboring policy modules. The project intentionally uses PBAC rather than user roles.

## Database and tests

Alembic migrations are in `backend/alembic/versions`. Run migrations with `alembic upgrade head` from `backend`.

Run the API suite from `backend`:

```bash
pytest
```

The tests use an isolated in-memory SQLite database and cover authentication, dashboard summaries, project/task operations, and PBAC denials.

## Assumptions and trade-offs

- Project membership is managed by the project owner using the registered user's numeric ID; the API does not expose a global user directory.
- Project owners are implicitly treated as members for access checks and are not duplicated in the membership table.
- The API issues a single JWT access token. Logout revokes that token until it expires; refresh tokens are outside the assignment scope.
- SQLite is used for fast tests while Compose runs MySQL, so deployment behavior should still be checked against the target MySQL version.
- Task list filtering and pagination are server-side. Task completion enforces required fields at the policy layer.

## Repository layout

```text
backend/   FastAPI application, migrations, and API tests
frontend/  React client
docs/      Project screenshots
```
