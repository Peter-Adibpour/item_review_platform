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

### `ui_server_side_templating`

This checkpoint adds a dark, server-rendered Jinja2 interface in front of the existing service layer. HTML routes set `include_in_schema=False`, and the JSON API routers, exception handlers, and `/docs` stay in place. Styles and page assets are mounted at `/static`.

The navbar links to the catalog, the add-item form, and Swagger. It also switches the active mock user between the `member` and `admin` accounts defined in `app/auth/users.py`, so a review can be submitted as a different user than the item owner.

**Routes:**

* `GET /` renders the item catalog, including category, description, and the average rating aggregated from reviews returned by the service layer.
* `GET /ui/items/new` and `POST /ui/items/new` render the item form and create an item through `ItemService`. A successful create redirects with status `303` to the new item's detail page.
* `GET /ui/items/{item_id}` renders one item, its average rating, and its reviews.
* `POST /ui/items/{item_id}/reviews` submits a review through `ReviewService`. Success redirects with status `303` back to the item. Domain validation errors, such as the daily review limit, re-render the page with an inline message.
