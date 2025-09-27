# Repository Guidelines

## Project Structure & Module Organization
- Root: `backend/` (FastAPI service), `frontend/` (Vue 3 + Vite UI), `docs/` (design/architecture), `.vscode/` (editor settings).
- Backend: app code under `backend/app/` (api, models, core, ai, services). Data lives in `backend/data/`. Scripts in `backend/app/scripts/`.
- Frontend: source in `frontend/src/`, static in `frontend/public/`, build output `frontend/dist/`.

## Build, Test, and Development Commands
- Backend (from `backend/`):
  - Install: `pip install -e .[dev]` (or `uv pip install -e .[dev]`).
  - Init DB: `python -m app.scripts.init_db`.
  - Run API: `uvicorn app.main:get_app --factory --reload --port 8000`.
  - Test: `pytest`.
- Frontend (from `frontend/`):
  - Dev: `npm run dev`
  - Build: `npm run build`
  - Preview: `npm run preview`

## Coding Style & Naming Conventions
- Python: 4‑space indent, type hints preferred. Formatting via Black (line length 100) and import order via isort (profile=black). Run `black . && isort .` in `backend/`.
- TS/Vue: 2‑space indent, PascalCase components, camelCase variables, kebab‑case file names where applicable.
- API routes live in `backend/app/api/` and use clear, resource‑oriented names.

## Testing Guidelines
- Framework: pytest. Place tests under `backend/tests/` using `test_*.py` naming.
- Favor small, focused unit tests for `core/`, `api/`, and `services/`; add integration tests for critical flows (auth, chat, knowledge upload).
- Aim for meaningful assertions; include edge cases (invalid input, permission checks).

## Commit & Pull Request Guidelines
- Commits: short imperative subject (<= 72 chars), optional scope, concise body when needed. Group related changes; avoid noisy formatting‑only commits.
- PRs: include purpose, summary of changes, screenshots for UI, and linked issues. Note any ops/config changes (`.env`, DB). Keep diffs focused.

## Security & Configuration Tips
- Do not commit secrets. Copy `backend/.env.example` to `backend/.env` and set SMTP, database, and JWT values. Frontend dev vars live in `frontend/.env.development`.
- Auth: registration/login endpoints are public; access to other routes requires Bearer JWT. Multi‑tenant is carried via `X-Tenant-ID` header and token claims.
- Tenant self‑registration creates a pending tenant; super admin must approve before login succeeds.
