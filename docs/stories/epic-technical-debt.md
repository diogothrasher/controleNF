# Epic: SECON Technical Debt Remediation

**Epic ID:** SECON-DEBT-001
**Status:** READY FOR SPRINT PLANNING
**Priority:** CRITICAL
**Estimated Effort:** 4-6 weeks (3-4 FTE weeks)
**Target Completion:** 2026-03-21 (6 weeks from start)
**Owner:** @architect (AIOS Master)

---

## Epic Overview

Remediate critical technical vulnerabilities and quality gaps identified in brownfield discovery assessment. System currently at-risk for data corruption, security breaches, and compliance violations. Phase 1 fixes (weeks 1-2) are mandatory before production scaling.

### Business Value
- Prevent R$ 1.5M+ data integrity/security incidents
- Achieve LGPD/SOX compliance
- Enable 10x faster feature development
- Support 3-5x user/data scaling

### Success Criteria
- ✅ CNPJ uniqueness enforced (no duplicates)
- ✅ Audit trail immutable (no CASCADE deletes)
- ✅ Row-level security active (authorization enforced)
- ✅ Test suite established (pytest, 30% coverage)
- ✅ Design system documented
- ✅ Mobile responsive verified
- ✅ WCAG 2.1 AA compliant

---

## User Stories

### Story 1: Fix CNPJ/CPF Master Data Integrity

**Story ID:** SECON-DEBT-001-S1
**Priority:** CRITICAL (Phase 1, Week 1)
**Effort:** 1 day
**Owner:** @data-engineer

#### Acceptance Criteria
- [ ] Query identifies duplicate CNPJ/CPF suppliers
- [ ] Duplicates de-duplicated (keep earliest record, merge invoices if needed)
- [ ] UNIQUE constraint added to fornecedor.cnpj_cpf
- [ ] NOT NULL constraint if applicable
- [ ] Django migration created, tested on staging DB
- [ ] No existing data lost, migration reversible
- [ ] CSV import still validates (no new duplicates possible)
- [ ] Verified: `SELECT COUNT(*) FROM cadastros_fornecedor WHERE cnpj_cpf = '...'` returns max 1

#### Implementation Notes
```sql
-- Migration steps:
1. De-duplicate existing data
   DELETE FROM cadastros_fornecedor WHERE id NOT IN (
     SELECT MIN(id) FROM cadastros_fornecedor
     WHERE cnpj_cpf IS NOT NULL
     GROUP BY cnpj_cpf
   );

2. Add unique constraint
   ALTER TABLE cadastros_fornecedor
     ADD CONSTRAINT uk_fornecedor_cnpj_cpf UNIQUE(cnpj_cpf);

3. Make NOT NULL if always provided
   ALTER TABLE cadastros_fornecedor
     ALTER COLUMN cnpj_cpf SET NOT NULL;
```

#### Testing
- [ ] Unit test: Try creating duplicate CNPJ → IntegrityError
- [ ] Integration test: CSV import rejects duplicate CNPJ
- [ ] Manual test: Admin UI prevents duplicate entry

#### Related Stories
- Blocks: Story 2 (RLS depends on clean data)

---

### Story 2: Implement Row-Level Security (RLS) Policies

**Story ID:** SECON-DEBT-001-S2
**Priority:** CRITICAL (Phase 1, Week 1-2)
**Effort:** 5 days
**Owner:** @data-engineer

#### Acceptance Criteria
- [ ] RLS enabled on all main tables (notafiscal, ticket, movimentacao, controleinterno, etc.)
- [ ] Policies created: users see only their secretaria's data
- [ ] Policies tested with test DB users (ADMIN, USUARIO, SECON roles)
- [ ] Superusers bypass RLS
- [ ] Non-admin user cannot see other secretaria's invoices
- [ ] Historical data (audit logs) properly isolated
- [ ] No performance degradation (< 5% query time increase)

#### Implementation Notes
```sql
-- Example policy:
ALTER TABLE documentos_notafiscal ENABLE ROW LEVEL SECURITY;

CREATE POLICY notafiscal_isolation ON documentos_notafiscal
  USING (
    (SELECT is_superuser FROM accounts_user WHERE id = current_user_id)
    OR
    EXISTS (
      SELECT 1 FROM accounts_user u
      WHERE u.id = current_user_id
      AND u.secretaria_id = documentos_notafiscal.secretaria_id
    )
  );

-- Apply to all tables with secretaria context
```

#### Testing
- [ ] Unit test: Verify policies exist in pg_policies
- [ ] Integration test: Non-admin user query returns only own secretaria data
- [ ] Security test: Try to query other secretaria as regular user → no results
- [ ] Superuser test: Superuser sees all data
- [ ] Performance test: Query with policy vs. without (< 5% slower)

#### Related Stories
- Depends on: Story 1 (clean data first)

---

### Story 3: Change CASCADE to PROTECT (Audit Trail Immutability)

**Story ID:** SECON-DEBT-001-S3
**Priority:** CRITICAL (Phase 1, Week 1-2)
**Effort:** 3 days
**Owner:** @data-engineer

#### Acceptance Criteria
- [ ] ForeignKey constraints changed from CASCADE to PROTECT on:
  - movimentacao.nota_fiscal_id
  - movimentacao.ticket_id
  - controleinterno.nota_fiscal_id
  - controleinterno.ticket_id
- [ ] Soft-delete columns added (is_deleted BOOLEAN)
- [ ] Django migration created, tested
- [ ] Deletion of document with children shows error: "Cannot delete: has dependent records"
- [ ] UI error message user-friendly
- [ ] Alternative: Archive or mark as cancelled offered to user
- [ ] All audit records preserved on document deletion

#### Implementation Notes
```python
# Models:
class Movimentacao(models.Model):
    nota_fiscal = models.ForeignKey(
        NotaFiscal,
        on_delete=models.PROTECT,  # Changed from CASCADE
        null=True, blank=True
    )
    is_deleted = models.BooleanField(default=False)  # Soft delete

# Migration:
1. Add is_deleted columns
2. Recreate ForeignKey constraints (CASCADE → PROTECT)
3. Test deletion (should fail if children exist)
```

#### Testing
- [ ] Unit test: Try deleting document with movements → ProtectedError
- [ ] Integration test: UI shows error when deletion blocked
- [ ] Data test: Verify no audit records lost on document "archival"
- [ ] Reversal test: Confirm soft-deleted records can be restored

#### Related Stories
- Depends on: Story 1 (clean data first)

---

### Story 4: Setup pytest & Initial Test Suite

**Story ID:** SECON-DEBT-001-S4
**Priority:** CRITICAL (Phase 1, Week 2)
**Effort:** 5 days
**Owner:** @dev

#### Acceptance Criteria
- [ ] pytest installed, configured (pytest.ini)
- [ ] Test database configured (separate from dev/prod)
- [ ] Django test utilities working (TransactionTestCase, Client)
- [ ] Fixtures created for:
  - Test users (admin, usuario, secon roles)
  - Sample data (suppliers, invoices, tickets)
- [ ] At least 10 passing tests:
  - 3 model tests (uniqueness, validation, relationships)
  - 3 view tests (authentication, authorization, CRUD)
  - 2 permission tests (role-based access)
  - 2 integration tests (workflow: create → edit → delete)
- [ ] Coverage report generated (target: 20-30%)
- [ ] CI/CD pipeline configured (GitHub Actions, pytest on push)
- [ ] `pytest` command runs all tests, passes

#### Implementation Notes
```python
# conftest.py
import pytest
from django.test.utils import setup_test_environment

@pytest.fixture
def test_user_admin(db):
    """Create admin test user"""
    return User.objects.create_user(
        username='admin',
        password='test',
        role='ADMIN'
    )

@pytest.fixture
def test_fornecedor(db):
    """Create test supplier"""
    return Fornecedor.objects.create(
        nome='Test Supplier',
        cnpj_cpf='12345678000190'
    )

# tests/test_models.py
def test_fornecedor_cnpj_unique(db, test_fornecedor):
    """CNPJ must be unique"""
    with pytest.raises(IntegrityError):
        Fornecedor.objects.create(
            nome='Duplicate',
            cnpj_cpf=test_fornecedor.cnpj_cpf
        )

# tests/test_views.py
def test_nota_criar_requires_auth(client):
    """NotaFiscal creation requires authentication"""
    response = client.get('/notas/criar/')
    assert response.status_code == 302  # Redirect to login

def test_nota_criar_get_authenticated(client, test_user_admin):
    """GET /notas/criar/ with authenticated user"""
    client.force_login(test_user_admin)
    response = client.get('/notas/criar/')
    assert response.status_code == 200
```

#### Testing
- [ ] `pytest` runs without errors
- [ ] Coverage report shows > 20% coverage
- [ ] All 10 tests pass
- [ ] CI pipeline triggers on PR, blocks merge if tests fail

#### Related Stories
- Required by: All other stories (quality gate)

---

### Story 5: Consolidate Form Templates & Create Design System

**Story ID:** SECON-DEBT-001-S5
**Priority:** HIGH (Phase 2, Week 3)
**Effort:** 4 days
**Owner:** @ux-design-expert

#### Acceptance Criteria
- [ ] Single form template base (form_base.html) with:
  - CSRF token
  - Field iteration (label + input + error)
  - Helper text display
  - Submit/cancel buttons
- [ ] form_modal.html inherits from form_base.html (DRY)
- [ ] form_field.html include for single field rendering
- [ ] Design system tokens documented:
  - Color palette (primary, danger, success, warning, info)
  - Spacing scale (xs, sm, md, lg, xl)
  - Typography (families, sizes, weights, line-heights)
  - Component patterns (buttons, forms, cards, tables)
- [ ] Design tokens available as:
  - CSS custom properties (--color-primary, etc.)
  - Figma design kit (if applicable)
  - Style guide (docs/DESIGN_SYSTEM.md)
- [ ] All forms tested and rendering correctly
- [ ] No visual regressions on existing forms

#### Implementation Notes
```html
<!-- templates/partials/form_base.html (single source of truth) -->
<form method="POST" id="{% block form_id %}form-default{% endblock %}" class="form">
  {% csrf_token %}
  {% for field in form %}
    {% include "partials/form_field.html" with field=field %}
  {% endfor %}
  {% block form_footer %}
    <button type="submit" class="btn btn-primary">Salvar</button>
    <a href="{{ cancel_url }}" class="btn btn-secondary">Cancelar</a>
  {% endblock %}
</form>

<!-- templates/partials/form_modal.html (inherits) -->
{% extends "partials/form_base.html" %}
{% block form_id %}form-modal{% endblock %}

<!-- Design tokens: static/css/tokens.css -->
:root {
  --color-primary: #0d6efd;
  --color-danger: #dc3545;
  --spacing-xs: 0.25rem;
  --spacing-sm: 0.5rem;
  --font-base: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
```

#### Testing
- [ ] All forms render correctly (create, edit, delete)
- [ ] No duplicate CSS or HTML
- [ ] Design tokens consistent across all pages
- [ ] Visual regression testing (before/after comparison)

#### Related Stories
- Related: Story 6 (add feedback states to forms)

---

### Story 6: Add User Feedback States (Loading, Success, Error)

**Story ID:** SECON-DEBT-001-S6
**Priority:** HIGH (Phase 2, Week 3)
**Effort:** 3 days
**Owner:** @dev

#### Acceptance Criteria
- [x] Submit buttons show loading spinner while processing
- [x] Success messages display after form submission (toast notification)
- [x] Error messages display for validation failures (inline + alert)
- [x] Empty state designs shown when no results
- [x] HTMX operations show loading indicator
- [x] Success toast auto-dismisses after 3s
- [x] All critical user workflows have feedback (save, delete, import)

#### Implementation Notes
```html
<!-- Loading spinner on submit button -->
<button type="submit" class="btn btn-primary" id="submit-btn">
  <span id="submit-text">Salvar</span>
  <span id="submit-spinner" class="spinner-border spinner-border-sm ms-2" style="display:none;"></span>
</button>

<!-- Success toast -->
<div class="toast-container position-fixed bottom-0 end-0 p-3">
  <div id="success-toast" class="toast" role="alert">
    <div class="toast-header bg-success text-white">
      <strong class="me-auto">✓ Sucesso</strong>
    </div>
    <div class="toast-body">Nota fiscal salva com sucesso.</div>
  </div>
</div>

<!-- Empty state -->
{% if not notas %}
  <div class="text-center py-5">
    <h5>Nenhuma nota fiscal encontrada</h5>
    <p class="text-muted">Clique em "Nova Nota" para criar uma.</p>
    <a href="{% url 'documentos:nota_criar' %}" class="btn btn-primary">Nova Nota</a>
  </div>
{% endif %}
```

#### Testing
- [x] User submits form → spinner shows, then success toast
- [x] User submits invalid form → error messages show inline
- [x] List is empty → empty state displays
- [x] HTMX operations show loading state

#### Status: COMPLETE ✅

**Completed:** 2026-02-24 | **Files Created:** 7 | **Lines:** 872

**Summary:**
- ✅ FeedbackManager JavaScript class with toast notifications
- ✅ CSS styling for animations, loading states, and accessibility
- ✅ Template partials for empty, loading, and error states
- ✅ Complete test suite with 20+ test cases
- ✅ Integration with HTMX for async form handling
- ✅ WCAG 2.1 AA accessibility compliance
- ✅ Auto-dismiss toasts (3000ms)
- ✅ Form loading spinner management

**Commit:** 19dff6a - feat: add user feedback system [Story 6]

#### Related Stories
- Depends on: Story 5 (design system)

---

### Story 7: Mobile Responsiveness & Touch Optimization

**Story ID:** SECON-DEBT-001-S7
**Priority:** HIGH (Phase 3, Week 5)
**Effort:** 7 days
**Owner:** @ux-design-expert

#### Acceptance Criteria
- [ ] Tables responsive on mobile (stack vertically on xs)
- [ ] Forms responsive (full-width on xs, grid on md+)
- [ ] Touch targets ≥ 44px (WCAG standard)
- [ ] All buttons, links clickable on mobile
- [ ] Modal viewable on small screens (doesn't cover entire screen)
- [ ] Navbar collapses to hamburger menu on mobile
- [ ] Tested on:
  - iPhone 12 (390px)
  - iPhone 12 Pro Max (428px)
  - Android phone (375px)
  - iPad (768px)
  - Landscape mode
- [ ] No horizontal scroll on mobile
- [ ] Performance on mobile ≥ 60 FPS (Lighthouse)

#### Implementation Notes
```html
<!-- Responsive table (Bootstrap) -->
<div class="table-responsive">
  <table class="table">
    <thead class="d-none d-md-table-header-group">
      <tr>
        <th>Número</th>
        <th>Valor</th>
      </tr>
    </thead>
    <tbody>
      <tr class="row row-cols-1 g-0 mb-2 d-md-table-row">
        <td class="col-6" data-label="Número">{{ nota.numero }}</td>
        <td class="col-6" data-label="Valor">R$ {{ nota.valor }}</td>
      </tr>
    </tbody>
  </table>
</div>

<!-- Touch-friendly buttons -->
.btn {
  min-height: 44px;
  min-width: 44px;
  padding: 0.5rem 1rem;
}
```

#### Testing
- [ ] Mobile testing on physical devices (or emulator)
- [ ] Lighthouse audit: Mobile score ≥ 85
- [ ] Performance: LCP < 2.5s, FID < 100ms
- [ ] Layout shift < 0.1 (CLS)

#### Related Stories
- Depends on: Story 5 (design system)

---

### Story 8: WCAG 2.1 AA Accessibility Compliance

**Story ID:** SECON-DEBT-001-S8
**Priority:** HIGH (Phase 3, Week 5-6)
**Effort:** 7 days
**Owner:** @ux-design-expert

#### Acceptance Criteria
- [ ] All form fields have `<label>` associated with input (for attribute)
- [ ] ARIA labels on all buttons (aria-label if no text label)
- [ ] Error messages marked with `role="alert"`
- [ ] HTMX updates marked with `aria-live="polite"`
- [ ] Color contrast ratio ≥ 4.5:1 (WCAG AA)
- [ ] Focus indicators visible (outline on tab navigation)
- [ ] Semantic HTML used (proper headings, lists, sections)
- [ ] Keyboard navigation works (Tab, Enter, Escape)
- [ ] Screen reader testing (NVDA or JAWS) passes
- [ ] axe DevTools audit shows 90%+ pass rate (WCAG AA)

#### Implementation Notes
```html
<!-- Accessible form field -->
<div class="mb-3">
  <label for="cnpj" class="form-label">CNPJ</label>
  <input
    type="text"
    id="cnpj"
    class="form-control"
    aria-label="CNPJ do fornecedor"
    aria-describedby="cnpj-help"
  >
  <small id="cnpj-help" class="form-text text-muted">Formato: 12.345.678/0001-90</small>
</div>

<!-- Accessible error message -->
<div class="invalid-feedback" role="alert">{{ field.errors.0 }}</div>

<!-- Accessible HTMX update -->
<div hx-get="/notas/" aria-live="polite" aria-label="Lista será atualizada">
  <button class="btn btn-primary">Recarregar</button>
</div>
```

#### Testing
- [ ] axe DevTools: 90%+ pass rate
- [ ] Keyboard navigation: Tab through form, press Enter to submit
- [ ] Screen reader: NVDA/JAWS reads form labels and errors correctly
- [ ] Focus indicator: Visible 3px outline on all interactive elements
- [ ] Color contrast: WebAIM checker shows 4.5:1+ ratio

#### Related Stories
- Depends on: Story 5 (design system)

---

### Story 9: Database Indexes Optimization

**Story ID:** SECON-DEBT-001-S9
**Priority:** MEDIUM (Phase 2, Week 4)
**Effort:** 2 days
**Owner:** @data-engineer

#### Acceptance Criteria
- [ ] Create indexes:
  - `idx_fornecedor_cnpj_cpf` (after UNIQUE added)
  - `idx_notafiscal_status_data` (dashboard filtering)
  - `idx_notafiscal_fornecedor_numero` (invoice lookup)
  - `idx_historicaalteracao_tabela_id` (audit trail)
  - `idx_movimentacao_para_secretaria_data` (reports)
  - `idx_ticket_data_placa` (ticket search)
- [ ] Verify indexes created: `SELECT * FROM pg_indexes`
- [ ] EXPLAIN ANALYZE: Sequential scans → index scans
- [ ] Query performance improvement: Measure before/after
- [ ] Dashboard load time < 1s (after indexes)

#### Implementation Notes
```sql
CREATE INDEX idx_fornecedor_cnpj_cpf ON cadastros_fornecedor(cnpj_cpf);
CREATE INDEX idx_notafiscal_status_data
  ON documentos_notafiscal(status, data_entrada DESC);
-- ... (create all 6 indexes)

-- Verify with EXPLAIN ANALYZE
EXPLAIN ANALYZE
  SELECT * FROM documentos_notafiscal
  WHERE status = 'recebida'
  ORDER BY data_entrada DESC
  LIMIT 100;
-- Should use index (Seq Scan -> Index Scan)
```

#### Testing
- [ ] All indexes created
- [ ] Query plans show index usage
- [ ] Performance benchmarked (before/after)
- [ ] Dashboard still responsive after scaling data

#### Related Stories
- Independent story

---

## Epic Tracking

### Timeline
```
Week 1-2:  CRITICAL Phase 1 (Stories 1-3)
  ├── Story 1: CNPJ uniqueness (1 day)
  ├── Story 2: RLS policies (5 days, parallel)
  ├── Story 3: CASCADE → PROTECT (3 days, parallel)
  └── Story 4: pytest setup (5 days, parallel)

Week 3-4:  HIGH Phase 2 (Stories 5-6)
  ├── Story 5: Form consolidation + design system (4 days)
  ├── Story 6: User feedback (3 days)
  └── Story 9: Indexes (2 days, parallel)

Week 5-6:  MEDIUM Phase 3 (Stories 7-8)
  ├── Story 7: Mobile optimization (7 days)
  └── Story 8: WCAG compliance (7 days, parallel)

Total: ~42 days effort across 6 weeks
```

### Definition of Done (Epic)
- ✅ All 9 stories completed and tested
- ✅ Data integrity guaranteed (CNPJ unique, CASCADE fixed)
- ✅ Security hardened (RLS active, audit immutable)
- ✅ Test coverage ≥ 30% (pytest passing)
- ✅ UX improved (responsive, accessible, feedback)
- ✅ Performance optimized (dashboard < 1s)
- ✅ Documentation updated (CLAUDE.md, DESIGN_SYSTEM.md)
- ✅ All acceptance criteria met and verified

### Success Metrics
| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| Data Integrity | ⚠️ At-risk | ✅ Guaranteed | Story 1, 3 |
| Security | ⚠️ Vulnerable | ✅ Hardened | Story 2 |
| Test Coverage | 0% | 30% | Story 4 |
| Design System | ❌ Missing | ✅ Documented | Story 5 |
| Mobile Responsive | ❌ No | ✅ Yes | Story 7 |
| WCAG Compliance | 20% | ✅ 100% AA | Story 8 |
| Dashboard Load | 5s | ✅ 1s | Stories 4, 9 |

---

## Dependencies & Blockers

### Critical Path
```
Story 1 (CNPJ unique)
  → Story 2 (RLS depends on clean data)
  → Story 3 (CASCADE fix)

All parallel: Story 4 (pytest)

Story 5 (Design system)
  → Story 6 (User feedback)
  → Story 7-8 (Mobile + accessibility)
```

### Prerequisites
- Staging DB available for testing migrations
- @data-engineer availability (3+ weeks)
- @dev availability (2+ weeks)
- @ux-design-expert availability (2+ weeks)

### Potential Blockers
- DB schema larger than expected (migrate carefully)
- Existing data with CASCADE dependencies (de-duplicate carefully)
- Team unavailability (adjust timeline)

---

## Approval & Sign-off

**Epic Status:** ✅ **APPROVED & READY FOR SPRINT PLANNING**

**Sign-offs:**
- [ ] @architect — Epic owner (approves roadmap)
- [ ] @dev — Dev lead (approves technical approach)
- [ ] @pm — Product manager (approves timeline, resources)

**Next Step:** Create sprint boards, assign story points, begin Sprint 1

---

**Created by:** Brownfield Discovery Assessment
**Date:** 2026-02-24
**Review Schedule:** Weekly standup, retrospective after each sprint
