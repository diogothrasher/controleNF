# SECON — Technical Debt Assessment (DRAFT)

**Consolidated from:** system-architecture.md, SCHEMA.md, DB-AUDIT.md, frontend-spec.md
**Status:** DRAFT (Phases 5-7: Specialist Review)
**Assessment Date:** 2026-02-24
**Scope:** Full-stack brownfield analysis

---

## Executive Summary

SECON is a **mature fiscal control system** (Django 5, PostgreSQL 16, Bootstrap 5) running on LAN for a municipal government. The system has **15+ identified technical debits** across system, database, and frontend layers. **3 CRITICAL vulnerabilities** (security/data integrity) and **multiple ALTO issues** (performance, compliance, UX) require immediate remediation.

**Overall Assessment:** HIGH RISK
- Data integrity gaps (CASCADE deletes, no RLS)
- Security vulnerabilities (plaintext data, no encryption)
- UX/frontend technical debt (no design system, duplicate templates)
- Infrastructure gaps (no tests, no caching, external CDN dependencies)

---

## Consolidated Debt Inventory

### SISTEMA (from system-architecture.md)

| ID | Debt | Severity | Impact | Effort | Notes |
|----|------|----------|--------|--------|-------|
| S1 | Falta de Suite de Testes | CRÍTICO | Alto | High | No pytest, no CI/CD validation |
| S2 | Código Duplicado em Forms | CRÍTICO | Alto | Low | form_base.html vs form_modal.html |
| S3 | Views Monolíticas | CRÍTICO | Médio | Medium | CSV import logic mixed in views |
| S4 | Dependências Não Pinadas | ALTO | Médio | Low | No requirements.lock, no pip-tools |
| S5 | CDN Externo (HTMX) | MÉDIO | Baixo | Low | HTMX 1.9.12 not vendored |
| S6 | Sem Estratégia de Cache | MÉDIO | Médio | Medium | No Redis, no in-memory cache |

### DATABASE (from SCHEMA.md + DB-AUDIT.md)

| ID | Debt | Severity | Impact | Effort | Notes |
|----|------|----------|--------|--------|-------|
| D1 | CNPJ/CPF sem UNIQUE | CRÍTICO | Alto | Low | allows duplicates, breaks integrity |
| D2 | CASCADE DELETE em Audit | CRÍTICO | Alto | Medium | movimentacao/controleinterno delete with parent |
| D3 | Sem RLS Policies | CRÍTICO | Alto | Medium | all data visible to any DB user |
| D4 | Sem Sensitive Data Masking | ALTO | Alto | Medium | CPF/CNPJ in plaintext, audit logs unencrypted |
| D5 | Audit Triggers Optional | ALTO | Médio | Low | scripts/enable_audit.sql not guaranteed active |
| D6 | Índices Faltantes | MÉDIO | Médio | Low | cnpj_cpf, status, data lookups slow |
| D7 | Polymorphic Enforcement | MÉDIO | Médio | Low | no CHECK constraints, orphan risk |
| D8 | Sem Encryption at Rest | MÉDIO | Alto | Medium | full DB unencrypted (unless AWS RDS) |

### FRONTEND (from frontend-spec.md)

| ID | Debt | Severity | Impact | Effort | Notes |
|----|------|----------|--------|--------|-------|
| F1 | Sem Design System | CRÍTICO | Alto | High | inconsistent UI, no components library |
| F2 | Form Templates Duplicadas | CRÍTICO | Médio | Low | form_base.html/form_modal.html identical logic |
| F3 | Sem User Feedback | CRÍTICO | Alto | Medium | no loading spinners, no success/error states |
| F4 | Mobile Não Otimizado | ALTO | Médio | Medium | tables not responsive, small touch targets |
| F5 | Acessibilidade Insuficiente | ALTO | Médio | Medium | no ARIA labels, semantic HTML gaps |
| F6 | CDN Dependencies | MÉDIO | Baixo | Low | Bootstrap/HTMX via external CDN |
| F7 | Sem Validação de Form | MÉDIO | Médio | Low | no real-time field feedback |
| F8 | Sem Toasts (Alerts) | MÉDIO | Médio | Low | unclear if operation succeeded |

---

## Severity Matrix & Prioritization

### CRÍTICO (5 issues) — Must Fix ASAP
```
┌─────────────────────────────────┐
│ SECURITY & DATA INTEGRITY RISKS │
├─────────────────────────────────┤
│ D1: CNPJ/CPF duplicates         │ → Data corrupted
│ D2: CASCADE DELETE              │ → Audit trail lost
│ D3: No RLS                      │ → Authorization breach
│ D1+D3: Master data unprotected  │ → Compliance violation
├─────────────────────────────────┤
│ UX/FRONTEND RISKS               │
├─────────────────────────────────┤
│ F1: No design system            │ → Hard to maintain, inconsistent
│ F2: Form duplication            │ → Bug fixes in 2 places
│ F3: No user feedback            │ → Users don't know if saved
├─────────────────────────────────┤
│ CODE QUALITY RISKS              │
├─────────────────────────────────┤
│ S1: No tests                    │ → Breaking changes undetected
│ S2: Duplicated forms            │ → Maintenance burden
│ S3: Monolithic views            │ → Hard to test, refactor
└─────────────────────────────────┘
```

### ALTO (5 issues) — Fix Soon
- D4: Sensitive data in plaintext (compliance, privacy)
- D5: Audit triggers optional (incomplete audit trail)
- S4: Deps not pinned (version conflicts)
- F4: Mobile UX broken (inaccessible to mobile users)
- F5: Accessibility fails (legal risk, non-compliant)

### MÉDIO (6 issues) — Plan for Sprint
- D6: Missing indexes (performance)
- D7: Polymorphic pattern (data consistency)
- D8: No encryption at rest (compliance)
- S5: External CDN (availability risk)
- S6: No caching (performance)
- F6-F8: Frontend polish (UX improvements)

---

## Risk Assessment

### Security Risks (CRITICAL)
**Threat:** Unauthorized data access, audit trail destruction, compliance violations
**Vectors:**
1. Missing RLS → Any DB user can see all data (invoices, suppliers, audit logs)
2. Plaintext sensitive data → CPF/CNPJ exposed if DB compromised
3. CASCADE deletes → Audit trail deleted with documents (irreversible)

**Mitigation Path:**
```
Week 1: Add RLS policies + UNIQUE(cnpj_cpf)
Week 2: Change CASCADE → PROTECT
Week 3: Enable encryption at rest
```

### Data Integrity Risks (CRITICAL)
**Threat:** Corrupted master data, orphaned records, inaccurate reports
**Vectors:**
1. No UNIQUE on cnpj_cpf → Duplicate suppliers silently created
2. Polymorphic pattern unforced → Orphan records possible
3. Audit triggers optional → Incomplete change tracking

**Impact:** Financial reports based on corrupted data

---

### Performance Risks (MEDIUM)
**Threat:** Slow dashboard, report generation timeouts
**Vectors:**
1. Missing indexes on frequent lookups
2. No query caching
3. Likely N+1 queries in list views

**Symptom:** Dashboard loads > 5 seconds with 100K documents

---

### Compliance Risks (HIGH)
**Threat:** Regulatory violations (LGPD, SOX, etc.)
**Vectors:**
1. Plaintext sensitive data (should be encrypted)
2. No encryption at rest
3. RLS missing (data isolation not enforced)
4. Audit trail not tamper-proof

**Impact:** Legal liability, fines

---

## Cost-Benefit Analysis

### Quick Wins (Low Effort, High Impact)
| Fix | Effort | Impact | ROI |
|-----|--------|--------|-----|
| Add UNIQUE(cnpj_cpf) | 1 day | Data integrity fixed | ⭐⭐⭐⭐⭐ |
| Add missing indexes | 2 days | Dashboard 2x faster | ⭐⭐⭐⭐ |
| Create requirements.lock | 1 day | Reproducible builds | ⭐⭐⭐⭐ |
| Consolidate form templates | 3 days | Reduce bugs | ⭐⭐⭐ |
| Add loading spinners | 2 days | Better UX | ⭐⭐⭐⭐ |

### Medium-Effort, High-Impact
| Fix | Effort | Impact | ROI |
|-----|--------|--------|-----|
| Implement RLS | 1 week | Security + compliance | ⭐⭐⭐⭐⭐ |
| Change CASCADE → PROTECT | 3 days | Prevent data loss | ⭐⭐⭐⭐⭐ |
| Add pytest + 60% coverage | 2 weeks | Regression testing | ⭐⭐⭐⭐ |
| Create design system | 1-2 weeks | Maintainability + UX | ⭐⭐⭐⭐ |
| Enable audit triggers | 2 days | Compliance + forensics | ⭐⭐⭐⭐ |

### Long-Term Investments
| Fix | Effort | Impact | Notes |
|-----|--------|--------|-------|
| Sensitive data encryption | 2-3 weeks | Compliance, LGPD | pgcrypto integration |
| Full-disk encryption | 1 week (ops) | Data at rest | OS/cloud level |
| Query caching (Redis) | 1-2 weeks | 3x performance | Cache invalidation strategy |
| Refactor monolithic views | 2-3 weeks | Testability, perf | Service layer extraction |

---

## Implementation Phases

### Phase 1: SECURITY CRITICAL (Weeks 1-2)
**Goal:** Stop data loss and security breaches

1. **Add UNIQUE(cnpj_cpf)** (1 day)
   - Query: De-duplicate existing data
   - Migration: Add constraint
   - Test: Import still works with dupe detection

2. **Change CASCADE → PROTECT** (3 days)
   - Models: Update ForeignKey(on_delete=...)
   - Migration: Validate no orphans
   - UI: Show error if deletion blocked ("Document has movements")

3. **Implement RLS (basic)** (1 week)
   - Enable RLS on all tables
   - Create policies: users see only their secretaria's data
   - Test: Verify data isolation

4. **Verify Audit Triggers** (2 days)
   - Run scripts/enable_audit.sql on production
   - Test: Verify HistoricoAlteracao records changes
   - Document: Deployment checklist

### Phase 2: HIGH-PRIORITY (Weeks 3-4)
**Goal:** Improve performance, compliance, and code quality

5. **Add Missing Indexes** (2 days)
   - Create indexes on (cnpj_cpf, status, data_entrada, etc.)
   - EXPLAIN ANALYZE to verify query plans improve

6. **Pin Dependencies** (1 day)
   - Generate requirements.lock
   - Document version strategy

7. **Consolidate Form Templates** (3 days)
   - Extract common form rendering to include
   - Reduce duplication
   - Add to component library

8. **Add pytest + Initial Tests** (1 week)
   - Configure pytest.ini
   - Write tests for models (uniqueness, integrity)
   - Setup CI pipeline

### Phase 3: MEDIUM-PRIORITY (Weeks 5-6)
**Goal:** UX improvements and frontend consistency

9. **Create Design System** (2 weeks)
   - Document Bootstrap customizations
   - Define component library (buttons, forms, tables)
   - Create storybook (optional)

10. **Add User Feedback Components** (1 week)
    - Loading spinners for HTMX operations
    - Success/error toast notifications
    - Empty state designs

11. **Mobile Optimization** (1 week)
    - Test on phone (iPhone, Android)
    - Fix table responsiveness
    - Ensure 44px touch targets

12. **Accessibility Fixes** (1 week)
    - Add ARIA labels
    - Fix semantic HTML
    - Test with screen reader (NVDA)

### Phase 4: LONG-TERM (Month 2+)
**Goal:** Scalability and compliance

13. **Sensitive Data Encryption** (2-3 weeks)
    - Use pgcrypto for CPF/CNPJ
    - Migrate existing data
    - Add application-level encryption layer

14. **Query Caching** (2 weeks)
    - Implement Redis
    - Cache frequent queries (suppliers, status counts)
    - Document invalidation strategy

15. **Refactor Monolithic Views** (3 weeks)
    - Extract CSV import to service layer
    - Split large view functions
    - Add view-level tests

---

## Specialist Review Questions

**Sent to @data-engineer (FASE 5):**
- [ ] Is audit trigger deployment automated?
- [ ] What RLS policies should be enforced (by secretaria only)?
- [ ] Should CASCADE → PROTECT be immediate or gradual?
- [ ] Any custom indexes needed beyond CNPJ/status/data?
- [ ] Data encryption strategy: app-level or pgcrypto?

**Sent to @ux-design-expert (FASE 6):**
- [ ] What mobile breakpoints are critical (iPhone 6, iPad)?
- [ ] Bootstrap customization themes (colors, spacing)?
- [ ] Loading state animations preference?
- [ ] Accessibility: WCAG 2.1 AA or AAA target?
- [ ] Design system priority: Figma, Storybook, or style guide?

**Sent to @qa (FASE 7):**
- [ ] Test coverage baseline required?
- [ ] CI/CD pipeline needed?
- [ ] Performance testing thresholds (dashboard load time)?
- [ ] Audit trail test scenarios?
- [ ] Regression test suite priority?

---

## Dependencies & Blockers

### Blockers (Must Resolve First)
- [ ] D1: CNPJ uniqueness (impacts all downstream work)
- [ ] D2: CASCADE review (determines if we can test deletions)
- [ ] S1: Test suite (needed to validate changes)

### Dependencies
- D3 (RLS) depends on D1 (CNPJ fixed)
- F1 (Design system) can proceed in parallel
- D8 (Encryption) depends on security review

---

## Next Steps

### FASE 5: @data-engineer Review
- [ ] Review DB-AUDIT.md
- [ ] Create `docs/reviews/db-specialist-review.md`
- [ ] Answer specialist questions
- [ ] Recommend priority order for Phase 1

### FASE 6: @ux-design-expert Review
- [ ] Review frontend-spec.md
- [ ] Create `docs/reviews/ux-specialist-review.md`
- [ ] Design system recommendations
- [ ] Mobile UX priorities

### FASE 7: @qa Review + Quality Gate
- [ ] Review full assessment
- [ ] Create `docs/reviews/qa-review.md`
- [ ] Quality gate: GO / NO-GO / NEEDS WORK

### FASE 8-10: Final Assessment & Epic Creation
- [ ] Consolidate specialist feedback into FINAL assessment
- [ ] Create executive report (TECHNICAL-DEBT-REPORT.md)
- [ ] Generate epic + stories for development

---

## Questions for Stakeholders

1. **Timeline:** Can we afford 6-8 weeks for Phase 1-2 fixes?
2. **Resources:** Do we have frontend, backend, and DBA bandwidth?
3. **Scope:** Start with critical fixes only, or include medium-priority?
4. **Testing:** How much test coverage is acceptable? (50%, 70%, 80%?)
5. **Deployment:** Can we deploy weekly, or batch changes monthly?

---

## Appendices

- **Appendix A:** Detailed debt inventory (source maps)
- **Appendix B:** Risk scoring methodology
- **Appendix C:** Phase 1 SQL scripts (UNIQUE, RLS, indexes)
- **Appendix D:** Phase 2 Pytest setup guide
- **Appendix E:** Component library checklist

---

**Status:** DRAFT — Awaiting specialist reviews (Phases 5-7) before finalization.
**Next Review:** After @data-engineer, @ux-design-expert, @qa feedback.
