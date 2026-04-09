# SECON — Database Security & Audit Report

**Database:** PostgreSQL 16
**Audit Date:** 2026-02-24
**Scope:** Security vulnerabilities, RLS gaps, audit trail integrity

---

## 1. Security Audit Results

### CRÍTICO — High-Severity Vulnerabilities

#### 1.1 No Row-Level Security (RLS) ⚠️ CRITICAL
**Status:** NOT IMPLEMENTED
**Impact:** ALL TABLES exposed to all users with DB access
**Affected Tables:** All (notafiscal, ticket, movimentacao, controleinterno, historicaalteracao, etc.)

**Current Reality:**
- Users with DB connection string can query any data
- No secretaria-based data isolation
- Violates authorization principle at DB level
- Audit records visible to non-authorized users

**Recommended RLS Policies:**
```sql
-- Example for notafiscal
ALTER TABLE notafiscal ENABLE ROW LEVEL SECURITY;

CREATE POLICY notafiscal_user_isolation ON notafiscal
  USING (
    EXISTS (
      SELECT 1 FROM accounts_user
      WHERE accounts_user.id = current_user_id
      AND accounts_user.secretaria_id = notafiscal.secretaria_id
    )
    OR (SELECT is_superuser FROM accounts_user WHERE id = current_user_id)
  );
```

**Effort:** Medium (apply to 8+ tables)

---

#### 1.2 CASCADE DELETE on Audit-Critical Documents ⚠️ CRITICAL
**Status:** ACTIVE & DANGEROUS
**Affected:** movimentacao, controleinterno linked to notafiscal/ticket
**On Delete Behavior:** CASCADE (irreversible)

**Scenario:**
1. NotaFiscal deleted from UI
2. All movimentacao records deleted
3. All controleinterno records deleted
4. Audit trail lost forever

**Current Models:**
- `movimentacao.nota_fiscal_id` → `on_delete=CASCADE`
- `controleinterno.nota_fiscal_id` → `on_delete=CASCADE`

**Recommendation:**
```python
# Change to PROTECT (prevent deletion) or SET NULL + archive table
nota_fiscal = models.ForeignKey(
    NotaFiscal,
    on_delete=models.PROTECT,  # Prevent cascade
    null=True,
    blank=True
)
```

**Impact if Unfixed:** Compliance violations (audit trail destruction), data loss

---

#### 1.3 Credentials Handling in `accounts.user` ⚠️ CRITICAL
**Status:** Standard Django (likely secure), but verify:
- Password: Hashed (bcrypt by default)? ✅
- Session tokens: Secure? ✅ (likely using Django signed cookies)
- API tokens: None configured? ⚠️ (check if REST API exists)
- .env secrets: Check if DB password in plaintext

**Recommendation:**
- Verify Django PASSWORD_HASHERS configuration
- Use strong secret key (DJANGO_SECRET_KEY)
- Rotate secrets on deployment
- Use environment-based secrets, not .env files in production

---

### ALTO — Medium-Severity Issues

#### 2.1 CNPJ/CPF Without UNIQUE Constraint ⚠️ HIGH
**Table:** fornecedor
**Field:** cnpj_cpf (varchar, NOT NULL ?)
**Issue:** Allows duplicate supplier records
**Impact:** Master data integrity, reporting inconsistencies

**Scenario:**
- Supplier "ACME Ltd" imported twice (CNPJ 12345678000190)
- 2 fornecedor records with same CNPJ
- Invoices split between duplicates
- Financial reports incorrect

**Current State:** ⚠️ NO UNIQUE CONSTRAINT
**Recommendation:**
```sql
-- Add unique constraint
ALTER TABLE cadastros_fornecedor
  ADD CONSTRAINT uk_fornecedor_cnpj_cpf UNIQUE(cnpj_cpf);

-- First: de-duplicate existing data
-- DELETE FROM cadastros_fornecedor WHERE id NOT IN (
--   SELECT MIN(id) FROM cadastros_fornecedor GROUP BY cnpj_cpf
-- );
```

**Effort:** Low (if no duplicates exist)

---

#### 2.2 No Sensitive Data Masking ⚠️ HIGH
**Affected Tables:**
- `cadastros.servidor` — CPF in plaintext
- `cadastros.fornecedor` — CNPJ/CPF in plaintext
- `accounts.user` — User data in plaintext

**Current Audit Access:**
- AuditMiddleware sets `app.usuario_id` in PostgreSQL session
- HistoricoAlteracao records ALL field changes, including CPF changes
- Audit data not encrypted

**Recommendation:**
- Encrypt sensitive columns (CPF, CNPJ) at rest
- Use PostgreSQL pgcrypto extension
- Mask sensitive data in audit logs
- Restrict audit table access via RLS

**Effort:** Medium

---

#### 2.3 Audit Trigger Implementation Status ⚠️ HIGH
**File:** scripts/enable_audit.sql
**Status:** OPTIONAL (not guaranteed active)
**Issue:** Audit trail may be incomplete

**Current Reality:**
- Audit triggers defined in scripts/enable_audit.sql
- Admin must manually run: `psql ... -f scripts/enable_audit.sql`
- No guarantee triggers are active in production
- SQLite fallback uses Django signals (less reliable)

**Production Requirement:**
- Run triggers on database initialization
- Verify triggers exist: `SELECT * FROM pg_trigger`
- Test trigger execution after deployment

**Recommendation:**
```python
# Ensure triggers run on migration
# In Django management command or migration
```

---

#### 2.4 Missing Indexes Causing Query Performance ⚠️ MEDIUM
**Impact:** Slow dashboard, report generation, searches

**Critical Missing Indexes:**
```sql
-- CNPJ/CPF lookup (high cardinality, frequent searches)
CREATE INDEX idx_fornecedor_cnpj_cpf ON cadastros_fornecedor(cnpj_cpf);

-- Invoice status filtering (dashboard)
CREATE INDEX idx_notafiscal_status_data ON documentos_notafiscal(status, data_entrada DESC);

-- Supplier lookup (invoicing workflow)
CREATE INDEX idx_notafiscal_fornecedor_numero
  ON documentos_notafiscal(fornecedor_id, numero, serie, tipo);

-- Audit report queries
CREATE INDEX idx_historicaalteracao_tabela_id
  ON auditoria_historicaalteracao(tabela, registro_id, data_alteracao DESC);

-- Movement reports
CREATE INDEX idx_movimentacao_para_secretaria_data
  ON documentos_movimentacao(para_secretaria_id, data_movimentacao DESC);

-- Ticket searches
CREATE INDEX idx_ticket_data_placa
  ON documentos_ticket(data DESC, placa_veiculo);
```

**Effort:** Low (SQL only)

---

### MÉDIO — Medium-Severity Issues

#### 3.1 Polymorphic Pattern Lacks DB Enforcement ⚠️ MEDIUM
**Affected:** movimentacao, controleinterno
**Pattern:** tipo_documento (NF|TICKET) + documento_id
**Issue:** No CHECK constraint validates consistency

**Risk Scenario:**
1. tipo_documento = 'NF' but nota_fiscal_id = NULL
2. documento_id points to deleted document
3. orphaned records silently created

**Recommendation:**
```sql
-- Add CHECK constraint
ALTER TABLE documentos_movimentacao
  ADD CONSTRAINT ck_movimentacao_polyphorphic
    CHECK (
      (tipo_documento = 'NF' AND nota_fiscal_id IS NOT NULL) OR
      (tipo_documento = 'TICKET' AND ticket_id IS NOT NULL)
    );

-- Add NOT NULL enforcement
ALTER TABLE documentos_movimentacao
  ALTER COLUMN tipo_documento SET NOT NULL;
```

**Effort:** Low

---

#### 3.2 Django Settings Security ⚠️ MEDIUM
**File:** app/secon/settings.py
**Checks:**
- ALLOWED_HOSTS configured? ✅ (default: localhost,127.0.0.1,192.168.13.73)
- SECRET_KEY strong & unique? ⚠️ (check deployment)
- DEBUG = false in production? ✅ (enforced)
- SECURE_SSL_REDIRECT disabled intentionally? ✅ (LAN-only)
- CSRF_TRUSTED_ORIGINS set? ⚠️ (check)

**Recommendation:**
- Audit settings.py for hardening
- Use environment-based configuration
- Document security exceptions (no HTTPS)

**Effort:** Low

---

#### 3.3 No Database Encryption at Rest ⚠️ MEDIUM
**Current:** Data stored unencrypted in PostgreSQL (unless AWS RDS encryption enabled)
**Scope:** Full database including audit trail, credentials

**Recommendation:**
- Enable PostgreSQL full-disk encryption (Linux-level)
- Use PostgreSQL native encryption (pgcrypto) for sensitive columns
- Document encryption strategy

**Effort:** Medium (operational)

---

### BAIXO — Low-Severity Issues

#### 4.1 HTMX via External CDN ⚠️ LOW
**Current:** HTMX 1.9.12 from CDN (not vendored)
**Risk:** External dependency for UI framework

**Recommendation:**
- Vendor HTMX in static/
- Pin version in requirements/package.json
- Consider npm for dependency management

---

#### 4.2 No Query Logging / Slow Query Detection ⚠️ LOW
**Current:** No pgAdmin or query log configured
**Impact:** Difficult to diagnose performance issues

**Recommendation:**
- Enable log_statement = 'all' in development
- Use log_min_duration_statement = 1000 in production (log >1s queries)
- Monitor with pgAdmin or similar

---

#### 4.3 Django Signals vs Database Triggers Inconsistency ⚠️ LOW
**Issue:** SQLite mode uses Django signals, PostgreSQL uses DB triggers
- Different audit implementations
- Dev-prod parity issues
- Signals can be missed if bypassed

**Recommendation:**
- Standardize on database triggers (more reliable)
- Use Django signals as fallback only
- Document signal binding in models.py

---

## 2. Data Integrity Checks

### Referential Integrity Status
| Constraint | Type | Status |
|-----------|------|--------|
| FK: servidor → secretaria | PROTECT | ✅ Good |
| FK: notafiscal → fornecedor | PROTECT | ✅ Good |
| FK: empenho → secretaria | PROTECT | ✅ Good |
| FK: movimentacao → notafiscal | **CASCADE** | ⚠️ **Risky** |
| FK: movimentacao → secretaria | PROTECT | ✅ Good |
| FK: controleinterno → notafiscal | **CASCADE** | ⚠️ **Risky** |
| FK: controleinterno → user | PROTECT | ✅ Good |

---

### Uniqueness Enforcement
| Table | Constraint | Enforced | Status |
|-------|-----------|----------|--------|
| secretaria | siafi_code | DB UNIQUE | ✅ Good |
| servidor | cpf | DB UNIQUE | ✅ Good |
| fornecedor | cnpj_cpf | **Missing** | ⚠️ **Gap** |
| notafiscal | (fornecedor, numero, serie, tipo, data_emissao) | DB UNIQUE | ✅ Good |
| ticket | (placa_veiculo, data, horario) | DB UNIQUE | ✅ Good |
| user | (username, email) | DB UNIQUE | ✅ Good |

---

## 3. Compliance & Audit Trail

### Audit Coverage
| Area | Coverage | Status |
|------|----------|--------|
| Field-level changes | HistoricoAlteracao (if triggers active) | ⚠️ Optional |
| Document creation/deletion | Partial (CASCADE deletes not tracked) | ⚠️ Gap |
| User actions | App-level (Django logging) | ✅ Present |
| Authorization failures | Django auth logs | ✅ Present |

### Recommended Improvements
- Trigger all audit via DB (not app-level)
- Prevent document deletion (PROTECT or archive)
- RLS for audit trail access control
- Immutable audit table (prevent updates)

---

## 4. Débitos Resumo

| Debt | Severity | Impact | Effort |
|------|----------|--------|--------|
| No RLS policies | CRÍTICO | Authorization breach | Medium |
| CASCADE DELETE on audit | CRÍTICO | Data loss, compliance | Medium |
| CNPJ/CPF not unique | CRÍTICO | Data integrity | Low |
| Sensitive data in plaintext | ALTO | Compliance, privacy | Medium |
| Audit triggers optional | ALTO | Incomplete audit | Low |
| Missing indexes | MÉDIO | Performance | Low |
| Polymorphic enforcement | MÉDIO | Data consistency | Low |
| No encryption at rest | MÉDIO | Compliance | Medium |

**Total CRÍTICO Issues:** 3
**Total ALTO Issues:** 2
**Total MÉDIO Issues:** 3

---

## 5. Remediation Roadmap

### Phase 1: Critical Fixes (1-2 weeks)
1. [ ] Add UNIQUE(cnpj_cpf) to fornecedor
2. [ ] Change CASCADE → PROTECT on movimentacao/controleinterno
3. [ ] Implement basic RLS policies for all tables
4. [ ] Verify audit triggers active in production

### Phase 2: High-Priority Fixes (2-4 weeks)
5. [ ] Add missing indexes
6. [ ] Implement CHECK constraints for polymorphic pattern
7. [ ] Enable audit trigger logging (log_statement)

### Phase 3: Medium-Priority Improvements (1 month+)
8. [ ] Sensitive data encryption (pgcrypto)
9. [ ] Query performance monitoring
10. [ ] Full-disk encryption at rest

---

## Next Steps
- Review with @data-engineer (FASE 5)
- Implement fixes in priority order
- Test on staging before production deployment
