---
name: FoundationPattern
description: Production-ready web application pattern for solo developers building MVPs with FastAPI, SQLite, HTLM/HTMX, vanilla JavaScript and vanilla CSS.
---

# FOUNDATION v3.1.0 Specification

Use this skill when the user wants to build or modify an application following the **FOUNDATION** pattern. This is a normative specification for building production-ready web applications.

## 1. Core Philosophy

- **Security by default**: CSRF, rate limiting, bcrypt, parameterized SQL.
- **Solo developer optimized**: No ORM complexity, no build tools, no JavaScript frameworks.
- **Production from day one**: Containers, volumes, reverse proxy, logging.
- **Clear upgrade path**: SQLite → libSQL → Turso without code changes.

## 2. Tech Stack (Non-Negotiable)

- **Backend**: FastAPI + Uvicorn + Python 3.11+
- **Database**: SQLite (WAL mode) or libSQL
- **Frontend**: Jinja2 + Vanilla CSS + **HTMX** (for dynamic updates) + Minimal JS
- **Container**: Podman/Docker + Multi-stage builds
- **Proxy**: Caddy (preferred) or Nginx

## 3. Directory Layout (Strict Rules)

- `app/`: Main application code.
  - `main.py`: Entry point.
  - `routes/`: Endpoint definitions.
  - `templates/`: Jinja2 templates (use `partials/` for HTMX).
  - `static/`: CSS, images and JS files.
- `volumes/`: Persistent storage.
  - `config/`: Configuration files and `.env`.
  - `data/`: SQLite database files.
  - `logs/`: Application and proxy logs.
- `deployment/`: Docker/Podman and Caddy/Nginx configuration.

## 4. Security Specification

- **Application**:
  - Implement CSRF protection for all mutating requests.
  - Apply rate limiting on public/sensitive endpoints.
  - Use `bcrypt` for password hashing. (check for python version compatibility)
  - **Always** use parameterized SQL queries (directly with SQLite/libSQL).
  - Use FastAPI(docs_url=None, redoc_url=None, openapi_url=None) to disable auto-generated docs in production.

- **Container**:
  - Use multi-stage builds.
  - Run as non-root user.
  - Mount volumes for persistence.

## 5. Data Layer (SQLite / libSQL)

- **Mode**: Always use **WAL (Write-Ahead-Logging)** mode.
- **Pragmas**: Set `journal_mode=WAL` and `synchronous=NORMAL`.
- **Migrations**: Handle schema evolution manually through versioned SQL scripts.
- **Abstraction**: Use a simple adapter to allow switching between SQLite and libSQL.
- **SQL in app**: All SQL queries should be defined in a separate module (e.g., `db/queries.py`) and executed with parameterization.


## 6. Frontend: HTMX & CSS

- **HTMX**:
  - Prefer HTMX for all dynamic interactivity.
  - Use **Jinja2 partials** for HTMX requests:
    - Check `HX-Request` header.
    - If present, return only the relevant template fragment.
- **CSS**:
  - Use Vanilla CSS. 
  - Avoid TailwindCSS unless explicitly requested.
  - Focus on rich aesthetics, premium design, and responsive layouts.

## 7. Module System

- **Contract**: Modules must be logically separated and decoupled.
- **Registry**: Modules should register themselves or be discoverable via a registry.
- **Config**: Use environment variables (`.env`) for module-level configuration.

## 8. Deployment & Operations

- **Reverse Proxy**: Use Caddy for automatic HTTPS.
- **Logging**: Implement structured logs with correlation IDs.
- **Pre-flight**: Always use a production checklist before deployment.

## Implementation Workflow

1. **Initialize**: Use `scripts/setup.py` from the skill directory to create the structure and initialize the DB/Admin.
2. **Security**: Ensure CSRF, rate limiting, and hashing are configured (automatically started by `setup.py`).
3. **Data**: Use the adapter pattern as shown in `examples/database_adapter.py`.
4. **UI**: Build layouts with Jinja2 and enhance with HTMX and Vanilla CSS.
5. **Deploy**: Use multi-stage `Dockerfile` and `docker-compose.yml`.
