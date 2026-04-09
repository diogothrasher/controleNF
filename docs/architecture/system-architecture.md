# SECON — System Architecture Documentation

**Project:** SECON (Controle Interno - Notas Fiscais / Tickets)
**Organization:** Prefeitura de Varginha
**Environment:** LAN (192.168.13.73, no HTTPS)
**Last Updated:** 2026-02-24

---

## 1. Stack Tecnológico

### Framework Principal
- **Django 5** — Web framework
- **Python 3.x** — Backend language
- **PostgreSQL 16** — Primary database
- **SQLite** — Development database

### Frontend
- **Bootstrap 5** — CSS framework
- **HTMX 1.9.12** — Via CDN (external, not vendored)
- **Vanilla JavaScript** — Minimal, mostly for HTMX behavior
- **Jinja2** — Django template engine

### Deployment
- **Docker Compose** — Orchestration
- **Gunicorn** — WSGI server (3 workers)
- **WhiteNoise** — Static file serving
- **PostgreSQL Docker** — Database container (port not exposed externally)

### Key Dependencies (from CLAUDE.md)
- Django 5
- PostgreSQL driver (psycopg2)
- openpyxl, pandas — Spreadsheet handling
- reportlab — PDF generation
- No type checking (no mypy configured)
- No linting configured
- No test suite configured

---

## 2. Estrutura do Projeto

### Directory Layout

```
app/                           # Django project root (WORKDIR in Docker)
├── secon/                     # Django settings, URLs, WSGI/ASGI
├── cadastros/                 # App: Master data
├── documentos/                # App: Core documents (NotaFiscal, Ticket, Movimentacao)
├── controle/                  # App: ControleInterno (audit records)
├── auditoria/                 # App: HistoricoAlteracao (change log)
├── accounts/                  # App: Custom User model
├── relatorios/                # App: Report generation (PDF, Excel)
├── core/                      # App: Dashboard, search, permissions, backup
└── manage.py                  # Django management

templates/                     # HTML templates (at repo root, NOT in app/)
├── base.html                  # Base layout with Bootstrap 5 + HTMX
├── documentos/
├── cadastros/
├── relatorios/
└── partials/                  # HTMX partial templates
    ├── form_modal.html        # Modal form template
    └── ...

static/                        # Static assets (CSS, JS, images)
├── css/
├── js/
└── images/

scripts/                       # SQL scripts
└── enable_audit.sql           # PostgreSQL audit triggers

docs/                          # Documentation
├── modelos_importacao/        # CSV import model references
└── [brownfield discovery]     # Architecture, reports, stories
```

**Important:** BASE_DIR = `app/`, ROOT_DIR = repo root. Templates and static files are in ROOT_DIR.

---

## 3. Django Apps & Data Flow

### cadastros — Master Data
**Purpose:** Core reference data used by all other models
**Models:** Secretaria, Servidor, Fornecedor, Despesa, Empenho, Versao
**Key Pattern:** Almost all other models have ForeignKeys to cadastros; uses `on_delete=PROTECT` throughout (referential integrity)

### documentos — Core Documents
**Purpose:** Primary document workflow and tracking
**Models:**
- **NotaFiscal** — Invoices with 8-stage status workflow
  - Status: recebida → encaminhada → em_analise → liquidada → aguardando_pagamento → paga (also devolvida, cancelada)
  - Uniqueness: fornecedor + numero + serie + tipo + data_emissao
- **Ticket** — Weighing tickets (import from weighing stations)
  - Uniqueness: placa_veiculo + data + horario
- **Movimentacao** — Document movement tracking between secretarias (polymorphic: NF or Ticket)

**Key Pattern:** All models inherit from `BaseModel` (provides `created_at`, `updated_at` timestamps)

### controle — Internal Audit
**Purpose:** Audit and analysis records
**Models:**
- **ControleInterno** — Linked to NotaFiscal or Ticket via polymorphic pattern (tipo_documento + documento_id + nullable FKs)

### auditoria — Change Log
**Purpose:** Field-level change tracking
**Models:**
- **HistoricoAlteracao** — Change history
- **Pattern:** AuditMiddleware sets `app.usuario_id` in PostgreSQL session for trigger-based auditing. In SQLite mode, uses Django signals instead.

### accounts — User Management
**Purpose:** Authentication and authorization
**Models:**
- Custom User model (extends AbstractUser)
- **Roles:** ADMIN, USUARIO, SECON
- **Location:** Users belong to a Secretaria

### relatorios — Report Generation
**Purpose:** Export and analysis
**Features:**
- PDF generation (reportlab)
- Excel export (openpyxl, pandas)
- Report types: notas, tickets, movimentacoes

### core — Dashboard & Utilities
**Purpose:** Dashboard, search, permissions, management commands
**Features:**
- Dashboard view
- Document search
- Backup/export functionality
- Management commands: seed_dev, import_csv, backup_db
- Permissions: role-based access control
- Sidebar context processor

---

## 4. Padrões Arquiteturais

### Authorization Pattern
**Pattern:** Role-based access via `core.permissions.require_roles(*roles)` decorator
**Applied AFTER:** `@login_required`
**Roles:** ADMIN, USUARIO, SECON
**Superusers:** Bypass role checks

```python
@login_required
@require_roles("ADMIN")
def some_view(request):
    # Implementation
```

### Polymorphic Document Pattern
**Used by:** Movimentacao, ControleInterno
**Pattern:**
- `tipo_documento`: "NF" or "TICKET"
- `documento_id`: integer FK
- `nota_fiscal`: nullable FK to NotaFiscal
- `ticket`: nullable FK to Ticket
- `save()` auto-sets `tipo_documento` and `documento_id` from whichever FK is populated

### HTMX Integration
**Used by:** Modal forms, partial updates
**Pattern:**
- `is_htmx(request)` — Check if request is HTMX
- `htmx_redirect(response, path)` — Return HTMX-compatible redirect
- Modal forms render via `partials/form_modal.html` (HTMX) or `form_base.html` (full page)

### BaseModel Inheritance
**Provides:** Automatic `created_at`, `updated_at` timestamps for all documents

### CSV Import Pattern
**Used by:** Tickets, other documents
**Helper Functions:**
- `_normalize_header(value)` — Normalize column names to snake_case
- `_find_best_header_row(dataframe, max_scan_rows=20)` — Auto-detect header row
- `_parse_int()`, `_parse_decimal()`, `_parse_date()`, `_parse_time()` — Type-safe parsing with error context
- `_read_spreadsheet(uploaded_file, sheet_name)` — Load any format (CSV, XLS, XLSX, ODS)
- `_validate_required_headers(rows, required_headers)` — Verify required fields

---

## 5. Configurações & Environment

### Environment-Driven Configuration
All config via environment variables (loaded by `docker-compose.yml`)

**Key Variables:**
- `DJANGO_SECRET_KEY` — Required, no fallback (fails fast)
- `DJANGO_DEBUG` — Defaults to `false`
- `DB_ENGINE` — postgres or sqlite (default: sqlite)
- `DJANGO_ALLOWED_HOSTS` — Comma-separated (default: localhost,127.0.0.1,192.168.13.73)

**Local Development:**
```bash
DB_ENGINE=sqlite DJANGO_SECRET_KEY=dev-key DJANGO_DEBUG=true python app/manage.py runserver
```

### Docker Production Setup
```bash
docker compose up -d --build
docker compose exec web python manage.py migrate
docker compose exec web python manage.py collectstatic --noinput
```

### Security Hardening (DEBUG=false)
- CSRF/session cookies
- X-Frame-Options
- No HTTPS — system runs on LAN only, so SECURE_SSL_REDIRECT is intentionally disabled

---

## 6. Débitos Identificados — Sistema

### 1. Falta de Suite de Testes
**Status:** AUSENTE
**Impact:** Alto
**Description:** Nenhuma suite de testes configurada (Django test framework não está sendo usado)
- Sem CI/CD pipeline
- Sem validação de regressão
- Risco de breaking changes

**Mitigação:** Implementar pytest, coverage, testes unitários para core apps

### 2. Código Duplicado em Formulários
**Status:** CRÍTICO
**Impact:** Alto
**Files:**
- `form_base.html` — Full page form
- `form_modal.html` — Modal form via HTMX
- Lógica de rendering duplicada

**Mitigação:** Consolidar em template inheritance, usar includes

### 3. Views Monolíticas
**Status:** CRÍTICO
**Impact:** Médio
**Description:** Views grandes em `documentos/views.py` com múltiplas responsabilidades
- CSV import logic misturada com view logic
- Falta de separação de concerns
- Difícil de testar

**Mitigação:** Extrair helpers em services/, usar class-based views ou view functions menores

### 4. Dependências Não Pinadas
**Status:** ALTO
**Impact:** Médio
**Description:** `requirements.txt` não tem versões explícitas ou está desatualizado
- Sem lock file (pip-tools, poetry, pipenv)
- Risco de breaking changes em updates

**Mitigação:** Implementar requirements.lock, usar pip-tools ou Poetry

### 5. CDN Externo para HTMX
**Status:** MÉDIO
**Impact:** Baixo
**Description:** HTMX 1.9.12 servido via CDN, não vendored
- Dependência de conectividade externa
- Sem fallback offline
- Possível breaking change se CDN muda

**Mitigação:** Vendor HTMX em static/, considerar npm

### 6. Sem Estratégia de Cache
**Status:** MÉDIO
**Impact:** Médio
**Description:** Nenhuma cache configurada (Redis, memcached, ou in-memory)
- Queries repetidas ao DB
- Dashboard pode ser lento com muitos documentos
- Sem cache de templates

**Mitigação:** Implementar Redis ou in-memory cache para queries frequentes

---

## 7. Integração com PostgreSQL

### Features Utilizadas
- Django ORM (models)
- Django migrations
- Referential integrity (on_delete=PROTECT)

### Features NÃO Utilizadas
- Row Level Security (RLS) — Veja DB-AUDIT.md
- Triggers — Audit triggers estão em scripts/enable_audit.sql mas não garantidamente acionados
- Views
- Stored procedures

---

## 8. Deployment

### Docker Compose (Production)
- **Web Container:** Gunicorn (3 workers)
- **Database Container:** PostgreSQL 16
- **Static Files:** WhiteNoise
- **Network:** Isolated (DB port not exposed)

### Management Commands
```bash
# Seed dev data (creates admin + sample data)
docker compose exec web python manage.py seed_dev

# Import CSV
docker compose exec web python manage.py import_csv --model cadastros.Fornecedor --file caminho.csv

# Backup database
docker compose exec web python manage.py backup_db --output backup.json

# Enable audit triggers (PostgreSQL recommended for production)
psql -h localhost -U secon -d secon -f scripts/enable_audit.sql
```

---

## 9. Technical Debt Summary

| Category | Count | Severity |
|----------|-------|----------|
| Testing | 1 | CRÍTICO |
| Code Quality | 2 | CRÍTICO |
| Dependencies | 1 | ALTO |
| Infrastructure | 2 | MÉDIO |
| Database | 1 (see DB-AUDIT.md) | CRÍTICO |
| Frontend | 8 (see frontend-spec.md) | MÉDIO |
| **TOTAL** | **15+** | **Mixed** |

---

## Next Steps

See `technical-debt-DRAFT.md` for prioritized debt assessment and implementation strategy.
