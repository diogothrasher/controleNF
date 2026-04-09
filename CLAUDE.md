# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

---

## Synkra AIOS Framework Guidelines

You are working with Synkra AIOS, an AI-Orchestrated System for Full Stack Development.

<!-- AIOS-MANAGED-START: core-framework -->
### Core Framework Understanding

Synkra AIOS is a meta-framework that orchestrates AI agents to handle complex development workflows. Always recognize and work within this architecture.
<!-- AIOS-MANAGED-END: core-framework -->

<!-- AIOS-MANAGED-START: agent-system -->
### Agent System

**Agent Activation:**
- Agents are activated with @agent-name syntax: @dev, @qa, @architect, @pm, @po, @sm, @analyst
- The master agent is activated with @aios-master
- Agent commands use the * prefix: *help, *create-story, *task, *exit

**Agent Context:**
When an agent is active:
- Follow that agent's specific persona and expertise
- Use the agent's designated workflow patterns
- Maintain the agent's perspective throughout the interaction
<!-- AIOS-MANAGED-END: agent-system -->

### Development Methodology

**Story-Driven Development:**
1. **Work from stories** - All development starts with a story in `docs/stories/`
2. **Update progress** - Mark checkboxes as tasks complete: [ ] → [x]
3. **Track changes** - Maintain the File List section in the story
4. **Follow criteria** - Implement exactly what the acceptance criteria specify

**Code Standards:**
- Write clean, self-documenting code
- Follow existing patterns in the codebase
- Include comprehensive error handling
- Add unit tests for all new functionality
- Use appropriate best practices for the language/framework

**Testing Requirements:**
- Run all tests before marking tasks complete
- Ensure linting passes where applicable
- Verify type checking where applicable
- Add tests for new features
- Test edge cases and error scenarios

### Best Practices

**When implementing features:**
- Check existing patterns first
- Reuse components and utilities
- Follow naming conventions
- Keep functions focused and testable
- Document complex logic

**When working with agents:**
- Respect agent boundaries (see `.claude/rules/agent-authority.md`)
- Use appropriate agent for each task
- Follow agent communication patterns
- Maintain agent context

**When handling errors:**
```python
try:
    # Operation
except Exception as error:
    # Log with context
    # Provide helpful error message
    raise
```

### Git & GitHub Integration

**Commit Conventions:**
- Use conventional commits: `feat:`, `fix:`, `docs:`, `chore:`, etc.
- Reference story ID when applicable: `feat: implement feature [Story 2.1]`
- Keep commits atomic and focused

**GitHub CLI Usage:**
- Ensure authenticated: `gh auth status`
- Use for PR creation: `gh pr create`
- Check org access: `gh api user/memberships`

### Rules System

AIOS loads contextual rules from `.claude/rules/` automatically. Key rule files:

| Rule File | Description |
|-----------|-------------|
| `agent-authority.md` | Agent delegation matrix and exclusive operations |
| `agent-handoff.md` | Agent switch compaction protocol for context optimization |
| `mcp-usage.md` | MCP server usage rules and tool selection priority |
| `workflow-execution.md` | 4 primary workflows (SDC, QA Loop, Spec Pipeline, Brownfield) |

Rules with `paths:` frontmatter only load when corresponding files are edited.

---

## SECON Project Overview

SECON is an internal fiscal control system (Controle Interno - Notas Fiscais / Tickets) for the Prefeitura de Varginha. Built with Django 5, PostgreSQL, Bootstrap 5, and HTMX. Runs on a LAN at 192.168.13.73 without HTTPS.

## Build & Run Commands

```bash
# Docker (production)
docker compose up -d --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py collectstatic --noinput

# Local development (SQLite)
DB_ENGINE=sqlite DJANGO_SECRET_KEY=dev-key DJANGO_DEBUG=true python app/manage.py runserver

# Migrations
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate

# Seed dev data (creates admin user + sample data)
docker compose exec web python manage.py seed_dev

# Management commands
docker compose exec web python manage.py import_csv --model cadastros.Fornecedor --file caminho.csv
docker compose exec web python manage.py backup_db --output backup.json

# PostgreSQL audit triggers (recommended for production)
psql -h localhost -U secon -d secon -f scripts/enable_audit.sql
```

There is no test suite or linter configured.

## Architecture

### Directory Layout

- `app/` — Django project root (WORKDIR in Docker). Contains `manage.py` and all Django apps.
- `app/secon/` — Django settings, root URLconf, WSGI/ASGI entry points.
- `templates/` — All HTML templates (at repo root, NOT inside `app/`). Uses `base.html` with Bootstrap 5 + HTMX.
- `static/` — Static assets (at repo root).
- `scripts/` — SQL scripts (audit triggers).
- `docs/` — Documentation and import model references.

**Important path note**: `BASE_DIR` = `app/`, `ROOT_DIR` = repo root. Templates and static files are in `ROOT_DIR`, not `BASE_DIR`.

### View & Template Patterns

Views use HTMX for modal/partial rendering:
- `is_htmx(request)` — Check if request is HTMX
- `htmx_redirect(response, path)` — Return HTMX-compatible redirect
- Modal forms render via `partials/form_modal.html` (HTMX) or `form_base.html` (full page)

### CSV Import Pattern

Tickets and other documents support bulk import from spreadsheets (CSV, XLS, XLSX, ODS). Helper functions in `documentos/views.py` handle parsing:
- `_normalize_header(value)` — Normalize column names to snake_case
- `_find_best_header_row(dataframe, max_scan_rows=20)` — Auto-detect header row by token matching
- `_parse_int()`, `_parse_decimal()`, `_parse_date()`, `_parse_time()` — Type-safe field parsing with error context
- `_read_spreadsheet(uploaded_file, sheet_name)` — Load and normalize any supported format
- `_validate_required_headers(rows, required_headers)` — Verify all required fields exist

When adding new bulk imports, reuse these functions. They handle non-standard formats (mixed delimiters, currency symbols, flexible date formats).

### Django Apps & Data Flow

**cadastros** — Master data (Secretaria, Servidor, Fornecedor, Despesa, Empenho, Versao). Almost all other models have ForeignKeys here. Uses `on_delete=PROTECT` throughout.

**documentos** — Core documents: NotaFiscal (invoices), Ticket (weighing tickets), Movimentacao (document movement tracking between secretarias). NotaFiscal has an 8-stage status workflow: recebida → encaminhada → em_analise → liquidada → aguardando_pagamento → paga (also devolvida, cancelada). All models inherit from `BaseModel` which provides `created_at` and `updated_at` timestamps.

**controle** — ControleInterno: internal audit/analysis records linked to either NotaFiscal or Ticket via polymorphic pattern (tipo_documento + documento_id + nullable FKs).

**auditoria** — HistoricoAlteracao: field-level change log. AuditMiddleware sets `app.usuario_id` in PostgreSQL session for trigger-based auditing. In SQLite mode, auditing uses Django signals instead.

**accounts** — Custom User model (extends AbstractUser). Three roles: ADMIN, USUARIO, SECON. Users belong to a Secretaria.

**relatorios** — Report generation views (notas, tickets, movimentacoes). Uses reportlab for PDF and pandas/openpyxl for Excel export.

**core** — Dashboard, document search, backup/export, management commands (seed_dev, import_csv, backup_db), permissions, and sidebar context processor.

### Authorization Pattern

Role-based access via `core.permissions.require_roles(*roles)` decorator. Always applied AFTER `@login_required`. Three roles: `"ADMIN"`, `"USUARIO"`, `"SECON"`. Superusers bypass role checks.

```python
@login_required
@require_roles("ADMIN")
def some_view(request):
```

### Polymorphic Document Pattern

Both `Movimentacao` and `ControleInterno` reference either a NotaFiscal or Ticket using:
- `tipo_documento`: "NF" or "TICKET"
- `documento_id`: integer FK
- `nota_fiscal`: nullable FK to NotaFiscal
- `ticket`: nullable FK to Ticket

The `save()` method auto-sets `tipo_documento` and `documento_id` from whichever FK is populated.

### Uniqueness Constraints

- **NotaFiscal**: fornecedor + numero + serie + tipo + data_emissao
- **Ticket**: placa_veiculo + data + horario
- **Empenho**: numero_empenho + secretaria

### Environment Configuration

All config via environment variables loaded by `docker-compose.yml` at runtime. The `.env.example` file in the repo is from the AIOS framework (contains LLM and Supabase keys) — it does NOT reflect SECON's Django configuration. SECON variables are injected via `docker-compose.yml` or set locally.

Key SECON variables:
- `DJANGO_SECRET_KEY` — Required, no fallback (fails fast)
- `DJANGO_DEBUG` — Defaults to `false`
- `DB_ENGINE` — `postgres` or `sqlite` (default: sqlite)
- `DJANGO_ALLOWED_HOSTS` — Comma-separated (default: localhost,127.0.0.1,192.168.13.73)

For local development, use the example: `DB_ENGINE=sqlite DJANGO_SECRET_KEY=dev-key DJANGO_DEBUG=true python app/manage.py runserver`

### Production Setup

- Gunicorn (3 workers) behind WhiteNoise for static files
- PostgreSQL 16 in Docker (port not exposed externally)
- Security hardening active when DEBUG=false (CSRF/session cookies, X-Frame-Options, etc.)
- No HTTPS — system runs on LAN only, so SECURE_SSL_REDIRECT is intentionally disabled

---

## Claude Code Specific Configuration

### Performance Optimization
- Prefer batched tool calls when possible for better performance
- Use parallel execution for independent operations
- Cache frequently accessed data in memory during sessions

### Tool Usage Guidelines
- Always use the Grep tool for searching, never `grep` or `rg` in bash
- Use the Task tool for complex multi-step operations
- Batch file reads/writes when processing multiple files
- Prefer editing existing files over creating new ones

### Session Management
- Track story progress throughout the session
- Update checkboxes immediately after completing tasks
- Maintain context of the current story being worked on
- Save important state before long-running operations

### Error Recovery
- Always provide recovery suggestions for failures
- Include error context in messages to user
- Suggest rollback procedures when appropriate
- Document any manual fixes required

### Testing Strategy
- Run tests incrementally during development (Django test suite if available)
- Test edge cases for each new feature
- Verify database migrations work both up and down

### Documentation
- Update relevant docs when changing functionality
- Keep CLAUDE.md synchronized with actual patterns
- Document breaking changes prominently
- Include code examples in complex sections
