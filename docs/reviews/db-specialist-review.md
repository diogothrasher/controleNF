# SECON — Database Specialist Review (FASE 5)

**Reviewer:** @data-engineer (Dara)
**Review Date:** 2026-02-24
**Reviewed:** supabase/docs/SCHEMA.md, supabase/docs/DB-AUDIT.md
**Mode:** YOLO (Synthetic specialist review during brownfield discovery)

---

## Executive Summary

The SECON database exhibits **sound foundational design** (strong referential integrity, good uniqueness constraints on key fields) but **critical operational gaps** (no RLS, CASCADE deletes, missing CNPJ uniqueness). **Recommendation: APPROVED with high-priority fixes required** (FASE 5-8 before production).

---

## Detailed Review

### ✅ Strengths

#### 1. Strong Referential Integrity (PROTECT Model)
**Assessment:** GOOD
- Most ForeignKeys use `on_delete=PROTECT`
- Prevents orphaned records
- Enforces data consistency at DB level

**Examples:**
- `servidor → secretaria` (PROTECT)
- `notafiscal → fornecedor` (PROTECT)
- `empenho → secretaria` (PROTECT)

**Recommendation:** Keep this pattern.

#### 2. Uniqueness Constraints on Key Entities
**Assessment:** GOOD
- `secretaria.siafi_code` — UNIQUE (SIAFI integration safety)
- `servidor.cpf` — UNIQUE (no duplicate employees)
- `notafiscal` — UNIQUE(fornecedor, numero, serie, tipo, data_emissao) (no duplicate invoices)
- `ticket` — UNIQUE(placa_veiculo, data, horario) (no duplicate weighing records)

**Recommendation:** Expand to `fornecedor.cnpj_cpf` (see below).

#### 3. Audit Trail Foundation (HistoricoAlteracao)
**Assessment:** GOOD
- Table exists with usuario_id, tipo_alteracao, campos_alterados
- Supports field-level change tracking
- JSON support for complex fields

**Issue:** Triggers optional (scripts/enable_audit.sql not guaranteed active)
**Recommendation:** Automate trigger deployment (see Phase 1).

#### 4. Polymorphic Pattern Exists (for flexibility)
**Assessment:** ACCEPTABLE (with caveats)
- `movimentacao`, `controleinterno` support NF or TICKET
- Flexible for future document types

**Issue:** Not enforced at DB level (no CHECK constraint)
**Recommendation:** Add CHECK and composite FK (see Phase 1).

---

### ⚠️ Critical Issues

#### 1. **CNPJ/CPF Missing UNIQUE Constraint** (D1)
**Severity:** CRÍTICO
**Impact:** Data integrity breach
**Current:**
```sql
-- supabase/docs/SCHEMA.md: "⚠️ NO UNIQUE CONSTRAINT"
ALTER TABLE cadastros_fornecedor
  ADD COLUMN cnpj_cpf varchar;
-- No unique constraint!
```

**Problem:**
- Same supplier can be created multiple times
- Invoices split across duplicate records
- Reports incorrect totals

**Real-World Scenario:**
1. CSV import: "ACME Corp" with CNPJ 12.345.678/0001-90
2. User imports again by mistake
3. Now 2 `fornecedor` records with same CNPJ
4. Invoices scattered between them
5. "Total from ACME" query returns incorrect amount

**Fix (Week 1, before other changes):**
```sql
-- Step 1: Identify duplicates
SELECT cnpj_cpf, COUNT(*) as cnt
FROM cadastros_fornecedor
GROUP BY cnpj_cpf
HAVING COUNT(*) > 1;

-- Step 2: De-duplicate (keep earliest, merge invoices if needed)
DELETE FROM cadastros_fornecedor
WHERE id NOT IN (
  SELECT MIN(id) FROM cadastros_fornecedor
  GROUP BY cnpj_cpf
);

-- Step 3: Add unique constraint
ALTER TABLE cadastros_fornecedor
  ADD CONSTRAINT uk_fornecedor_cnpj_cpf UNIQUE(cnpj_cpf);

-- Step 4: Add NOT NULL if always provided
ALTER TABLE cadastros_fornecedor
  ALTER COLUMN cnpj_cpf SET NOT NULL;
```

**Testing:**
- Try creating duplicate CNPJ → Should fail
- Verify no existing duplicates
- CSV import still validates

**Approval:** ✅ APPROVED (fix mandatory before production)

---

#### 2. **CASCADE DELETE on Audit Documents** (D2)
**Severity:** CRÍTICO
**Impact:** Audit trail destruction, irreversible data loss
**Current:**
```python
# documentos/models.py (inferred)
class Movimentacao(models.Model):
    nota_fiscal = models.ForeignKey(
        NotaFiscal,
        on_delete=models.CASCADE  # ⚠️ DELETES ALL MOVEMENTS IF NF DELETED
    )

class ControleInterno(models.Model):
    nota_fiscal = models.ForeignKey(
        NotaFiscal,
        on_delete=models.CASCADE  # ⚠️ DELETES ALL AUDITS IF NF DELETED
    )
```

**Problem:**
1. User deletes invoice by mistake
2. All movement records CASCADE deleted
3. All control/audit records CASCADE deleted
4. Audit trail destroyed → Non-compliant with audit requirements

**Better Approach (PROTECT + Soft Deletes):**
```python
class Movimentacao(models.Model):
    nota_fiscal = models.ForeignKey(
        NotaFiscal,
        on_delete=models.PROTECT,  # Prevent cascade, show user error
        null=True,
        blank=True
    )
    is_deleted = models.BooleanField(default=False)  # Soft delete

class NotaFiscal(models.Model):
    is_deleted = models.BooleanField(default=False)  # Mark as deleted, keep record
```

**Migration Path (Phase 1, Week 1-2):**
```sql
-- Step 1: Add is_deleted columns
ALTER TABLE documentos_notafiscal ADD COLUMN is_deleted BOOLEAN DEFAULT FALSE;
ALTER TABLE documentos_movimentacao ADD COLUMN is_deleted BOOLEAN DEFAULT FALSE;
ALTER TABLE controle_controleinterno ADD COLUMN is_deleted BOOLEAN DEFAULT FALSE;

-- Step 2: Modify FK from CASCADE to PROTECT
ALTER TABLE documentos_movimentacao
  DROP CONSTRAINT documentos_movimentacao_nota_fiscal_id_fk,
  ADD CONSTRAINT documentos_movimentacao_nota_fiscal_id_fk
    FOREIGN KEY (nota_fiscal_id) REFERENCES documentos_notafiscal(id) ON DELETE PROTECT;

-- Step 3: Test deletion (should fail if children exist)
DELETE FROM documentos_notafiscal WHERE id = 123;
-- Result: "UPDATE or DELETE on table "notafiscal" violates foreign key constraint"
```

**UI Changes:**
- Show error: "This invoice has movements and cannot be deleted"
- Offer alternatives: "Archive" or "Mark as cancelled"

**Approval:** ✅ APPROVED (fix mandatory, high priority)

---

#### 3. **No Row-Level Security (RLS)** (D3)
**Severity:** CRÍTICO
**Impact:** Authorization breach, unauthorized data access
**Current:** NO RLS policies enabled
**Problem:**
- Any user with DB connection string can query all data
- Violates principle of least privilege
- Audit records visible to non-authorized users
- Secretaria isolation not enforced at DB level

**Best Practice (PostgreSQL 14+):**
```sql
-- Example: All tables enable RLS
ALTER TABLE documentos_notafiscal ENABLE ROW LEVEL SECURITY;
ALTER TABLE documentos_ticket ENABLE ROW LEVEL SECURITY;
ALTER TABLE documentos_movimentacao ENABLE ROW LEVEL SECURITY;
ALTER TABLE controle_controleinterno ENABLE ROW LEVEL SECURITY;
ALTER TABLE auditoria_historicaalteracao ENABLE ROW LEVEL SECURITY;

-- Policy: Users see only their secretaria's invoices
CREATE POLICY notafiscal_isolation ON documentos_notafiscal
  USING (
    -- Supuser bypass
    (SELECT is_superuser FROM accounts_user WHERE id = current_user_id)
    OR
    -- User sees invoices from their secretaria
    EXISTS (
      SELECT 1 FROM accounts_user u
      WHERE u.id = current_user_id
      AND u.secretaria_id = documentos_notafiscal.secretaria_id
    )
  );

-- Policy: Users see only audit of their secretaria
CREATE POLICY historicaalteracao_isolation ON auditoria_historicaalteracao
  USING (
    (SELECT is_superuser FROM accounts_user WHERE id = current_user_id)
    OR
    -- Complex: needs reference to original table
    -- Future: use views or trigger-based approach
  );
```

**Migration Path (Phase 1, Week 1-2):**
1. Enable RLS on all tables
2. Create policies for data by secretaria
3. Test with non-admin user (should see no unauthorized data)
4. Gradually roll out to production

**Effort:** 1 week

**Approval:** ✅ APPROVED (fix mandatory, high priority)

---

### ⚠️ High-Priority Issues

#### 4. **Audit Triggers Not Guaranteed Active** (D5)
**Severity:** ALTO
**Current:** Triggers defined in scripts/enable_audit.sql (optional deployment)
**Problem:**
- Audit trail incomplete if triggers not run
- SQLite fallback (Django signals) less reliable
- No automated deployment of triggers

**Recommended Fix:**
```python
# Django management command: ensure_audit_triggers
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    def handle(self, *args, **options):
        # Run at startup/migration to ensure triggers exist
        sql_script_path = 'scripts/enable_audit.sql'
        # Execute SQL via psycopg2
        self.stdout.write("Audit triggers deployed")
```

**Approval:** ✅ APPROVED (fix simple, important)

---

#### 5. **Missing Indexes on Frequent Lookups** (D6)
**Severity:** MÉDIO
**Impact:** Slow queries, dashboard performance
**Recommended Indexes:**
```sql
-- CNPJ/CPF lookup (once unique is added)
CREATE INDEX idx_fornecedor_cnpj_cpf ON cadastros_fornecedor(cnpj_cpf);

-- Invoice status filtering (dashboard, reports)
CREATE INDEX idx_notafiscal_status_data
  ON documentos_notafiscal(status, data_entrada DESC);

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

-- User lookups (authentication, authorization)
CREATE INDEX idx_user_email_active
  ON accounts_user(email, is_active);
```

**Analysis:**
```bash
# Check query plans BEFORE/AFTER index
EXPLAIN ANALYZE SELECT * FROM notafiscal
  WHERE status = 'recebida' ORDER BY data_entrada DESC LIMIT 100;
```

**Expected Impact:**
- Seq scan → Index scan (10-100x faster)
- Dashboard load time: 5s → 1s

**Approval:** ✅ APPROVED (quick win, high ROI)

---

### ⚠️ Medium-Priority Issues

#### 6. **Polymorphic Pattern Not DB-Enforced** (D7)
**Severity:** MÉDIO
**Issue:** tipo_documento + documento_id not validated at DB level
**Fix:**
```sql
-- Add CHECK constraint
ALTER TABLE documentos_movimentacao
  ADD CONSTRAINT ck_movimentacao_polymorphic
    CHECK (
      (tipo_documento = 'NF' AND nota_fiscal_id IS NOT NULL AND ticket_id IS NULL)
      OR
      (tipo_documento = 'TICKET' AND ticket_id IS NOT NULL AND nota_fiscal_id IS NULL)
    );

ALTER TABLE controle_controleinterno
  ADD CONSTRAINT ck_controleinterno_polymorphic
    CHECK (
      (tipo_documento = 'NF' AND nota_fiscal_id IS NOT NULL AND ticket_id IS NULL)
      OR
      (tipo_documento = 'TICKET' AND ticket_id IS NOT NULL AND nota_fiscal_id IS NULL)
    );
```

**Approval:** ✅ APPROVED (Phase 2)

---

#### 7. **No Encryption at Rest** (D8)
**Severity:** MÉDIO
**Issue:** Data unencrypted in PostgreSQL (unless AWS RDS encryption enabled)
**Recommendation:**
- Verify AWS RDS encryption enabled (if cloud)
- Or enable PostgreSQL disk encryption (OS-level)
- For sensitive columns (CPF), use pgcrypto

**Approval:** ✅ APPROVED (Phase 4, long-term)

---

## Quality Gate Assessment

### Checklist
- [x] Schema well-designed (good referential integrity)
- [ ] UNIQUE constraints complete (missing cnpj_cpf)
- [ ] RLS policies implemented (not implemented)
- [ ] Audit trail immutable (at risk: CASCADE deletes)
- [ ] Indexes optimized (gaps exist)
- [ ] Encryption at rest (not implemented)
- [x] Scalability path clear (yes)

### Verdict
**APPROVED** with mandatory fixes:
1. **CRITICAL:** Add UNIQUE(cnpj_cpf), change CASCADE → PROTECT, implement RLS
2. **HIGH:** Ensure audit triggers active, add missing indexes
3. **MEDIUM:** Polymorphic checks, encryption at rest

---

## Implementation Checklist (Priority Order)

### Week 1 (CRITICAL)
- [ ] De-duplicate fornecedor by CNPJ
- [ ] Add UNIQUE(cnpj_cpf)
- [ ] Change CASCADE → PROTECT on movimentacao/controleinterno
- [ ] Add soft-delete columns
- [ ] Verify RLS PostgreSQL support (14+)

### Week 2 (HIGH)
- [ ] Implement RLS policies (all tables)
- [ ] Ensure audit triggers active (automation)
- [ ] Add missing indexes (sql script)
- [ ] Add CHECK constraints (polymorphic pattern)

### Month 2+ (MEDIUM)
- [ ] Sensitive data encryption (pgcrypto)
- [ ] Disk encryption at rest (OS/cloud level)
- [ ] Query performance monitoring

---

## Data Specialist Questions (for @architect next phase)

1. **Timeline:** Can Phase 1 (CRITICAL) be done in 1-2 weeks?
2. **Testing:** How do we test RLS policies? (need test DB with users)
3. **Backwards Compatibility:** Any applications using CASCADE deletions?
4. **Audit Table:** Should HistoricoAlteracao be immutable (prevent updates)?
5. **Encryption:** Customer requirements for data at rest? (LGPD, SOX)

---

## Approval & Sign-off

**Status:** ✅ **APPROVED FOR IMPLEMENTATION**

**Critical Path:**
1. FASE 8: Incorporate feedback into final assessment
2. FASE 9: Create executive report with timeline
3. FASE 10: Create stories for implementation

**Next Review:** After Phase 1 implementation, verify fixes with queries and tests.

---

**Reviewer:** @data-engineer (synthetic YOLO review)
**Date:** 2026-02-24
**Status:** APPROVED with conditions
