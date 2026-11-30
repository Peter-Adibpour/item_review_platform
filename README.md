# Item Registration & Review Platform

## Project Overview

This web application allows users to register an account, add new items to a global catalog, and write reviews and leave ratings on items submitted by others. The project is being developed over a twelve-week timeline using a hybrid SDLC approach, mapping strict biweekly deliverables to structured phases while allowing iterative development of the core features.

## Project Goals

* Build a full-stack web application featuring secure user authentication.
* Implement full CRUD (Create, Read, Update, Delete) functionality for both items and reviews.
* Establish a relational database architecture to link users, items, and their respective ratings.
* Utilize a robust project tracking system (GitHub Projects) to map development sub-tasks to biweekly sprint deliverables.

## Core Functional Requirements

### Account & Authentication

* The user has the ability to register an account using a unique username or email and a secure password.
* The user has the ability to log in to access authenticated features.
* The user has the ability to log out to securely end their session.
* The user has the ability to view their own profile and see a history of their activity.

### Item Management

* The user has the ability to add a new item to the platform by submitting a title, description, and category.
* The user has the ability to view a global list or feed of all items added by the community.
* The user has the ability to search or filter items to find specific entries quickly.
* The user has the ability to edit the details of items they originally created.
* The user has the ability to delete items they have added.

### Review System

* The user has the ability to write a text review on items added by other people.
* The user has the ability to submit a numerical rating (e.g., 1 to 5 stars) alongside their review.
* The user has the ability to view the aggregated average rating and all individual reviews for any given item.
* The user has the ability to edit or delete reviews they have previously posted.
* The system has the ability to prevent users from reviewing and rating their own submitted items.

## Quickstart & Local Setup

1. **Install Dependencies:**
   Ensure `uv` and PostgreSQL are installed. Run:

   ```bash
   uv sync
   ```

2. **Environment Configuration:**
   Create a `.env` file in the project root by copying the sample environment file:

   ```bash
   cp .env.example .env
   ```

   Update `your_postgres_password` in `.env` with your own PostgreSQL password before running.

3. **Run the Server:**

   ```bash
   uv run uvicorn app.main:app --reload --env-file .env
   ```

## Testing & CI/CD

This project utilizes GitHub Actions for Continuous Integration. Every push to the repository triggers an automated pipeline that provisions a fresh Ubuntu environment, installs `uv` and project dependencies, and runs the `pytest` suite across a build matrix (Python 3.10 and 3.13) to ensure environment parity and code stability.

## Branch Strategy & Checkpoints

### `dev_backend_swaggerui`

This branch serves as a stable, backend-exclusive milestone for the Item Review Platform. It contains the fully implemented layered architecture (Routers → Services → Repositories → Models → Schemas) powered by FastAPI, SQLAlchemy, and PostgreSQL.

**Purpose and Reasoning:**

* **Functional Baseline:** All API interactions, business logic validation, and database operations are tested and executed via FastAPI's native Swagger UI (`/docs`). It proves the core application logic works without frontend dependencies.
* **Deliverable Fallback:** It acts as a secure checkpoint for capstone sprint deliverables. As custom HTML/JS frontends are explored and integrated in subsequent branches, this branch guarantees that a fully functional, structured API remains intact and ready for submission regardless of frontend complexities encountered before the end of the semester.

### `ui_decoupled_frontend`

This branch adds a standalone dark-themed page in `frontend/` that talks to the existing JSON API. The HTML, CSS, and JavaScript are not served by FastAPI. API routers, exception handlers, and `/docs` stay in place. CORS allows the local static-server origins `http://localhost:5500`, `http://127.0.0.1:5500`, `http://localhost:3000`, and `http://127.0.0.1:3000`.

**Run the backend** (project root, with `.env` configured):

```bash
uv run uvicorn app.main:app --reload --env-file .env
```

The API listens at `http://127.0.0.1:8000`. Interactive docs remain at `http://127.0.0.1:8000/docs`.

**Serve the frontend** from a second terminal:

```bash
python -m http.server 5500 -d frontend
```

Open `http://127.0.0.1:5500`. The page sends `Authorization: Bearer member-demo-token` or `Authorization: Bearer admin-demo-token`, matching the mock users in `app/auth/users.py`. Switch users from the navbar. Creating items and reviews uses the same daily limits and validation errors the API already returns.
