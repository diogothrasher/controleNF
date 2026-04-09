# SECON - Project Mandates & Conventions

This document defines the foundational mandates and architectural standards for the SECON project. These instructions take absolute precedence over general workflows.

## 🏗️ Core Architecture & Stack

- **Stack:** Django 5.x, PostgreSQL 16 (Prod) / SQLite (Dev), Bootstrap 5, HTMX.
- **Pathing:**
  - `BASE_DIR` is the `app/` directory (where `manage.py` lives).
  - `ROOT_DIR` is the repository root.
  - **CRITICAL:** `templates/` and `static/` are located in the `ROOT_DIR`, NOT inside the `app/` directory.
- **Database Integrity:** Use `on_delete=PROTECT` for all ForeignKeys to master data (Secretaria, Servidor, Fornecedor, etc.).
- **Audit System:** PostgreSQL uses session-based triggers (`app.usuario_id`). SQLite uses Django signals. Never bypass the `AuditMiddleware`.

## 🛠️ Development Methodology

- **Story-Driven Development:** All work MUST start from a story in `docs/stories/`. Update task checkboxes and the "File List" section in the story file as you progress.
- **HTMX Pattern:** Prefer HTMX for dynamic interactions (modals, partial updates).
  - Use `is_htmx(request)` to detect HTMX requests.
  - Render modals via `partials/form_modal.html`.
  - Use `htmx_redirect` for redirects within HTMX context.
- **Polymorphic Pattern:** `Movimentacao` and `ControleInterno` models reference documents via a pair of fields: `tipo_documento` ("NF" or "TICKET") and `documento_id`. Always ensure both the specific FK (e.g., `nota_fiscal`) and the generic fields are synchronized.
- **CSV Import:** Reuse helpers in `documentos/views.py` (`_read_spreadsheet`, `_normalize_header`, `_find_best_header_row`) for all file import features.

## 📏 Coding Standards

- **Naming:** Follow Django's snake_case convention for models and fields.
- **Permissions:** Apply `@login_required` followed by `@require_roles("ADMIN", "SECON", "USUARIO")`. Superusers bypass these checks.
- **Error Handling:** Use try-except blocks with context-aware logging. For imports, provide specific row/column error messages.
- **Testing:** Add unit tests to the `tests/` directory for all new functionality. Ensure existing tests pass before completing tasks.

## 🚀 Workflow & Git

- **Conventional Commits:** Use the format `type: description [Story ID]`.
  - Example: `feat: implement ticket validation [Story 2.3]`
- **Migrations:** Always check migrations with `makemigrations --check` and ensure they are reversible if complex logic is involved.
- **No Deletions:** Business records are generally immutable or use soft-deletion logic. Do not implement hard deletes in the UI unless explicitly requested.

## 🔐 Security & Environment

- **Secrets:** Never commit `.env` files or hardcode keys. Use environment variables.
- **SSL:** The system runs on a LAN (192.168.13.73) without HTTPS; do not enable `SECURE_SSL_REDIRECT`.
- **Audit:** Ensure `scripts/enable_audit.sql` is updated if new audited tables are added to PostgreSQL.
