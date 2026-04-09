# SECON — Database Schema Documentation

**Database:** PostgreSQL 16
**Migration Tool:** Django ORM + migrations
**Last Updated:** 2026-02-24

---

## 1. Schema Overview

### Tables Inventory

| App | Table | Purpose | Records Est. | Status |
|-----|-------|---------|--------------|--------|
| **cadastros** | secretaria | Government departments | < 20 | Production |
| | servidor | Employees | < 500 | Production |
| | fornecedor | Suppliers/vendors | < 1000 | Production |
| | despesa | Expense categories | < 100 | Production |
| | empenho | Budget commitments | < 10K | Production |
| | versao | Data versions/timestamps | < 100 | Production |
| **documentos** | notafiscal | Invoices | < 100K | Production |
| | ticket | Weighing tickets | < 50K | Production |
| | movimentacao | Document movement | < 50K | Production |
| **controle** | controleinterno | Audit records | < 10K | Production |
| **auditoria** | historicaalteracao | Change log | < 500K | Production (if triggers enabled) |
| **accounts** | user | Custom user model | < 100 | Production |
| **relatorios** | (none) | Report views only | — | N/A |
| **core** | (none) | Utilities only | — | N/A |

**Total:** ~14 main tables + Django internals (auth_*, django_*)

---

## 2. Core Tables & Relationships

### cadastros.secretaria
```
Columns:
- id (PK, int)
- nome (varchar, NOT NULL)
- siafi_code (varchar, unique, required for SIAFI integration)
- created_at, updated_at (timestamps)

Constraints:
- PK: id
- UNIQUE: siafi_code

Indexes:
- idx_secretaria_nome (on nome)
```

### cadastros.servidor
```
Columns:
- id (PK, int)
- nome (varchar, NOT NULL)
- cpf (varchar, unique, NOT NULL)
- secretaria_id (FK to secretaria)
- cargo (varchar)
- created_at, updated_at

Constraints:
- PK: id
- UNIQUE: cpf
- FK: secretaria_id → secretaria.id (on_delete=PROTECT)

Indexes:
- idx_servidor_cpf
- idx_servidor_secretaria_id
```

### cadastros.fornecedor
```
Columns:
- id (PK, int)
- nome (varchar, NOT NULL)
- cnpj_cpf (varchar) — ⚠️ NO UNIQUE CONSTRAINT
- endereco (text)
- email (varchar)
- telefone (varchar)
- contato (varchar)
- created_at, updated_at

Constraints:
- PK: id
- ⚠️ MISSING: UNIQUE(cnpj_cpf) — allows duplicates

Indexes:
- idx_fornecedor_nome
- ⚠️ MISSING: idx_fornecedor_cnpj_cpf
```

### documentos.notafiscal
```
Columns:
- id (PK, int)
- fornecedor_id (FK to cadastros.fornecedor)
- numero (varchar, NOT NULL)
- serie (varchar, NOT NULL)
- tipo (varchar, choices: NF, NFS, etc.)
- data_emissao (date, NOT NULL)
- data_entrada (date)
- valor_total (decimal)
- status (varchar, choices: recebida, encaminhada, em_analise, liquidada, aguardando_pagamento, paga, devolvida, cancelada)
- numero_processo_betha (varchar)
- anexos (JSONField or separate table?) — check models.py
- created_at, updated_at

Constraints:
- PK: id
- FK: fornecedor_id → fornecedor.id (on_delete=PROTECT)
- UNIQUE: (fornecedor_id, numero, serie, tipo, data_emissao)

Indexes:
- idx_notafiscal_status
- idx_notafiscal_data_entrada
- idx_notafiscal_fornecedor_id
- ⚠️ MISSING: Composite index on (fornecedor, numero, serie, tipo)
```

### documentos.ticket
```
Columns:
- id (PK, int)
- placa_veiculo (varchar, NOT NULL)
- data (date, NOT NULL)
- horario (time, NOT NULL)
- peso (decimal)
- carga (text)
- destino (varchar)
- created_at, updated_at

Constraints:
- PK: id
- UNIQUE: (placa_veiculo, data, horario)

Indexes:
- idx_ticket_placa_veiculo
- idx_ticket_data
```

### documentos.movimentacao
```
Columns:
- id (PK, int)
- tipo_documento (varchar, enum: 'NF', 'TICKET') — Polymorphic discriminator
- documento_id (int)
- nota_fiscal_id (FK, nullable to notafiscal)
- ticket_id (FK, nullable to ticket)
- de_secretaria_id (FK to secretaria)
- para_secretaria_id (FK to secretaria)
- data_movimentacao (date)
- motivo (text)
- created_at, updated_at

Constraints:
- PK: id
- FK: nota_fiscal_id → notafiscal.id (on_delete=CASCADE) — ⚠️ DELETE can cascade
- FK: ticket_id → ticket.id (on_delete=CASCADE) — ⚠️ DELETE can cascade
- FK: de_secretaria_id, para_secretaria_id → secretaria.id (on_delete=PROTECT)
- CHECK: (tipo_documento IN ('NF', 'TICKET'))

Indexes:
- idx_movimentacao_documento (on documento_id)
- idx_movimentacao_data_movimentacao
```

### controle.controleinterno
```
Columns:
- id (PK, int)
- tipo_documento (varchar, enum: 'NF', 'TICKET')
- documento_id (int)
- nota_fiscal_id (FK, nullable to notafiscal)
- ticket_id (FK, nullable to ticket)
- tipo_analise (varchar, choices: analise, aprovacao, rejeicao, etc.)
- observacoes (text)
- analista_id (FK to accounts.user)
- data_analise (date)
- created_at, updated_at

Constraints:
- PK: id
- FK: nota_fiscal_id → notafiscal.id (on_delete=CASCADE) — ⚠️ DELETE can cascade
- FK: ticket_id → ticket.id (on_delete=CASCADE) — ⚠️ DELETE can cascade
- FK: analista_id → accounts_user.id (on_delete=PROTECT)

Indexes:
- idx_controleinterno_documento (on documento_id)
- idx_controleinterno_data_analise
```

### accounts.user (Custom User Model)
```
Columns:
- id (PK, int)
- username (varchar, unique)
- email (varchar, unique)
- password (hashed)
- first_name, last_name (varchar)
- is_active (bool)
- is_staff (bool)
- is_superuser (bool)
- date_joined (timestamp)
- secretaria_id (FK to cadastros.secretaria)
- role (varchar, choices: ADMIN, USUARIO, SECON)
- created_at, updated_at

Constraints:
- PK: id
- UNIQUE: username, email
- FK: secretaria_id → secretaria.id (on_delete=PROTECT)

Indexes:
- idx_user_username
- idx_user_email
- idx_user_secretaria_id
```

### auditoria.historicaalteracao
```
Columns:
- id (PK, int)
- tabela (varchar, NOT NULL) — Table name
- registro_id (int, NOT NULL) — Record ID
- usuario_id (FK to accounts.user, nullable)
- tipo_alteracao (varchar, choices: INSERT, UPDATE, DELETE)
- campos_alterados (JSONField) — JSON of {field: {old, new}}
- data_alteracao (timestamp, NOT NULL)
- created_at, updated_at

Constraints:
- PK: id
- FK: usuario_id → accounts_user.id (on_delete=SET NULL)

Indexes:
- idx_historicaalteracao_tabela (on tabela)
- idx_historicaalteracao_registro_id
- idx_historicaalteracao_usuario_id
- idx_historicaalteracao_data_alteracao
```

---

## 3. Key Relationships

### Dependency Graph
```
secretaria (hub)
  ← servidor (many)
  ← fornecedor (many)
  ← movimentacao (many, de/para)
  ← controleinterno (few, analyst belongs to secretaria)
  ← user (many, belongs to)

fornecedor → notafiscal (many)
  → movimentacao (many)
  → controleinterno (many)

notafiscal
  → movimentacao (CASCADE DELETE) ⚠️
  → controleinterno (CASCADE DELETE) ⚠️

ticket
  → movimentacao (CASCADE DELETE) ⚠️
  → controleinterno (CASCADE DELETE) ⚠️
```

### Referential Integrity
- **PROTECT:** Most ForeignKeys (prevents orphaning)
- **CASCADE:** Document children (movimentacao, controleinterno) on notafiscal/ticket delete ⚠️

---

## 4. Constraints & Uniqueness

### Unique Constraints
| Table | Constraint | Status |
|-------|-----------|--------|
| secretaria | siafi_code | ✅ PRESENT |
| servidor | cpf | ✅ PRESENT |
| fornecedor | cnpj_cpf | ⚠️ **MISSING** — allows duplicates |
| notafiscal | (fornecedor, numero, serie, tipo, data_emissao) | ✅ PRESENT |
| ticket | (placa_veiculo, data, horario) | ✅ PRESENT |
| empenho | (numero_empenho, secretaria) | ✅ PRESENT |
| user | username, email | ✅ PRESENT |

---

## 5. Indexes

### Existing Indexes
- Automatic on Primary Keys
- ForeignKey indexes (auto-created by Django ORM)
- Manual indexes on frequently queried columns (likely)

### Missing Indexes ⚠️
| Table | Columns | Query Pattern | Impact |
|-------|---------|--------------|--------|
| fornecedor | cnpj_cpf | Lookup by CNPJ/CPF | HIGH |
| notafiscal | (fornecedor, numero, serie, tipo) | Uniqueness check | HIGH |
| notafiscal | status, data_entrada | List/filter operations | MEDIUM |
| movimentacao | para_secretaria_id, data_movimentacao | Report queries | MEDIUM |
| controleinterno | tipo_analise, data_analise | Reporting | MEDIUM |
| historicaalteracao | tabela, registro_id | Audit queries | MEDIUM |

---

## 6. Data Integrity Gaps

### 1. Polymorphic Pattern Fragility ⚠️
**Issue:** tipo_documento + documento_id columns not enforced at DB level
- No CHECK constraint validates (tipo_documento IN ('NF', 'TICKET'))
- FK columns (nota_fiscal_id, ticket_id) could be inconsistent with tipo_documento
- Risk: Orphaned documento_id values

**Recommendation:**
- Add CHECK constraints
- Consider composite FK pattern or database triggers

### 2. CASCADE DELETE Risk ⚠️
**Issue:** movimentacao and controleinterno use CASCADE on notafiscal/ticket delete
- If document deleted, audit trail AND movement records deleted
- Violates audit trail immutability principle
- Irreversible data loss

**Recommendation:**
- Change to PROTECT or SET NULL
- Soft deletes with is_deleted flag
- Archival table for deleted documents

### 3. CNPJ/CPF Without Uniqueness ⚠️
**Issue:** fornecedor.cnpj_cpf has no UNIQUE constraint
- Can have duplicate suppliers
- Breaks supplier master data integrity
- Import workflows may create duplicates

**Recommendation:**
- Add UNIQUE(cnpj_cpf)
- Consider adding NOT NULL if always provided
- De-duplication script for existing data

### 4. No Row-Level Security (RLS) ⚠️
**Issue:** All data accessible to any user with DB access
- No data isolation by secretaria
- Violates authorization principle (role-based access)
- Audit trail not RLS-protected

**Recommendation:**
- Implement PostgreSQL RLS policies
- Enforce at DB level (defense in depth)

---

## 7. Data Types & Storage

### Potential Issues
| Field | Type | Issue |
|-------|------|-------|
| cnpj_cpf | varchar | Could be bare digits or formatted — validation missing |
| valor_total | decimal | No scale specified — may lose precision |
| anexos | JSONField? | Unclear if stored in DB or file system — see models.py |
| campos_alterados | JSONField | Audit trail clarity depends on JSON structure |

---

## 8. Performance Considerations

### Query Patterns
1. **Documento lookup by NF number:** `SELECT * FROM notafiscal WHERE fornecedor_id=? AND numero=? AND serie=? AND tipo=?`
   - Composite index recommended

2. **User dashboard:** `SELECT * FROM notafiscal WHERE status IN (...) ORDER BY data_entrada DESC LIMIT 100`
   - Needs idx_notafiscal_status, idx_notafiscal_data_entrada

3. **Audit trail:** `SELECT * FROM historicaalteracao WHERE tabela=? AND registro_id=? ORDER BY data_alteracao DESC`
   - Needs idx_historicaalteracao_tabela, idx_historicaalteracao_registro_id

4. **Report generation:** Joins across notafiscal, fornecedor, secretaria, user
   - May need query optimization, caching

### N+1 Query Risk
- Views likely load notafiscal + fornecedor for each row
- Dashboard list views could cause O(n) DB queries
- Recommendation: Use `select_related()`, `prefetch_related()`

---

## 9. Summary of Débitos

| Debt | Severity | Impact | Effort |
|------|----------|--------|--------|
| Missing UNIQUE on cnpj_cpf | CRÍTICO | Data integrity | Low |
| CASCADE DELETE risk | CRÍTICO | Data loss | Medium |
| No RLS policies | ALTO | Authorization breach | Medium |
| Missing indexes | MÉDIO | Query performance | Low |
| Polymorphic pattern enforcement | MÉDIO | Data consistency | Medium |
| N+1 query patterns | MÉDIO | Dashboard performance | Low |

---

## Next Steps
See `DB-AUDIT.md` for security audit and `technical-debt-DRAFT.md` for prioritized fixes.
