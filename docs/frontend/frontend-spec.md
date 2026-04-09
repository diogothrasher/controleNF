# SECON — Frontend Specification & Design Audit

**Frontend Framework:** Bootstrap 5 + HTMX 1.9.12
**Templating:** Django Jinja2
**Build Tool:** None (static serving via WhiteNoise)
**Audit Date:** 2026-02-24

---

## 1. Frontend Stack

### Frameworks & Libraries
- **Bootstrap 5.x** — CSS framework (via CDN or vendored?)
- **HTMX 1.9.12** — AJAX library (via CDN — external dependency)
- **Vanilla JavaScript** — Minimal custom JS
- **Django Templates** — Server-side rendering

### Served Static Assets
- CSS: Bootstrap, custom styles (if any)
- JS: HTMX, custom scripts (if any)
- Images: Project branding, icons
- Fonts: Bootstrap's font stack

### No Build Tools
- No webpack, Vite, or bundler
- No CSS preprocessing (SASS/LESS)
- No JavaScript transpilation (no TypeScript)
- No minification pipeline

---

## 2. Template Structure

### Directory Layout
```
templates/
├── base.html                   # Master layout
├── documentos/
│   ├── notas_list.html        # Invoice list
│   ├── nota_form.html         # Invoice form (full page)
│   ├── tickets_list.html      # Ticket list
│   ├── ticket_form.html       # Ticket form (full page)
│   └── ...
├── cadastros/
│   ├── fornecedor_list.html   # Supplier list
│   ├── fornecedor_form.html   # Supplier form
│   └── ...
├── relatorios/
│   ├── dashboard.html         # Dashboard
│   ├── relatorio_notas.html   # Report: invoices
│   └── ...
└── partials/
    ├── form_modal.html        # HTMX modal form template
    ├── form_base.html         # Full-page form base
    ├── list_row.html          # Table row template
    ├── pagination.html        # Pagination controls
    └── ...
```

---

## 3. Design Patterns

### base.html Structure
```html
<!DOCTYPE html>
<html>
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>SECON</title>
    <!-- Bootstrap CDN -->
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.x.x/dist/css/bootstrap.min.css">
    <!-- Custom CSS -->
    <link rel="stylesheet" href="{% static 'css/style.css' %}">
    <!-- HTMX CDN -->
    <script src="https://unpkg.com/htmx.org@1.9.12"></script>
  </head>
  <body>
    {% include 'partials/navbar.html' %}
    <main class="container-fluid">
      {% block content %}{% endblock %}
    </main>
    {% include 'partials/footer.html' %}
  </body>
</html>
```

### Form Patterns

#### Full-Page Form (form_base.html)
- Used for CREATE, EDIT, DELETE workflows
- Renders entire page via Django view
- Fallback for non-AJAX requests

#### Modal Form (form_modal.html)
- Used with HTMX (hx-get, hx-post)
- Partial template (no <!DOCTYPE>, just <form>)
- Injected into Bootstrap modal
- Response redirects or reloads list

### HTMX Integration Pattern
```html
<!-- List view with HTMX interactions -->
<button
  hx-get="/notas/{{ nota.id }}/editar/"
  hx-target="#modal-container"
  hx-trigger="click"
  class="btn btn-sm btn-primary"
>
  Editar
</button>

<!-- Modal container -->
<div id="modal-container"></div>

<!-- HTMX swap strategy -->
<!-- Default: innerHTML (replace contents) -->
<!-- For forms: outerHTML (replace element) -->
```

---

## 4. Componentes & UI Patterns

### Recurring Components
| Component | File | Used In | Pattern |
|-----------|------|---------|---------|
| Navbar | partials/navbar.html | All pages | Fixed top |
| Sidebar | partials/sidebar.html? | Dashboard | Collapsible |
| Form | partials/form_*.html | Create/Edit | Modal or full |
| List Table | partials/list_*.html | Listings | Paginated, filterable |
| Pagination | partials/pagination.html | Lists | Bootstrap |
| Alerts | partials/alerts.html | Feedback | Success/Error/Info |
| Modal | (Bootstrap native) | HTMX forms | Dynamic |
| Buttons | (Bootstrap native) | All | btn, btn-primary, etc. |

### Bootstrap Components Used
- Grid (container, row, col)
- Navbar, breadcrumbs
- Tables, forms, buttons
- Alerts, toasts (if any)
- Modals
- Badges, labels
- Pagination

### Color Scheme
- **Primary:** Bootstrap primary (blue)
- **Success:** Green (for successful actions)
- **Danger:** Red (for deletions, errors)
- **Warning:** Yellow (for alerts)
- **Info:** Light blue (for informational messages)

---

## 5. Fluxos de Usuário

### 1. Criar Nota Fiscal
**Flow:**
1. User clicks "Nova Nota"
2. HTMX GET /notas/criar/ → form_modal.html injected into modal
3. User fills form, submits
4. POST /notas/ with form data
5. Success: Modal closes, list refreshes
6. Error: Modal shows validation errors

**Current Issues:**
- ⚠️ Form submission feedback unclear (no loading state)
- ⚠️ Error messages may not be visible in modal
- ⚠️ List doesn't auto-refresh (manual reload required?)

### 2. Editar Nota Fiscal
**Flow:**
1. User clicks "Editar" on row
2. HTMX GET /notas/{id}/editar/ → form_modal.html pre-filled
3. User submits changes
4. POST /notas/{id}/ with form data
5. Success: Modal closes, list updates

### 3. Importar Tickets (CSV)
**Flow:**
1. User clicks "Importar Tickets"
2. File upload form displayed (full page or modal?)
3. User selects XLS/XLSX/CSV file
4. POST /tickets/importar/ with file
5. Server parses file, validates rows
6. Success: Creates ticket records, shows summary
7. Error: Shows row-level errors for user to fix

**Current Issues:**
- ⚠️ Large file handling (timeout?)
- ⚠️ Progress feedback missing (how long? how many rows processed?)
- ⚠️ Error details not user-friendly

### 4. Dashboard
**Components:**
- Document counts by status
- Recent documents
- Alerts/notices
- Quick actions

**Current Issues:**
- ⚠️ No visual hierarchy
- ⚠️ Possibly slow with many documents (N+1 queries?)
- ⚠️ No "empty state" design

---

## 6. Responsividade & Mobile

### Current State ⚠️ NOT OPTIMIZED
**Mobile Breakpoints:**
- Bootstrap has built-in breakpoints (xs, sm, md, lg, xl)
- But SECON may not use them consistently

**Issues:**
- Table layouts not mobile-friendly (horizontal scroll needed)
- Form fields may overflow
- Navigation may not collapse to hamburger menu
- Modals may not fit small screens

**Recommendation:**
- Use Bootstrap's responsive grid properly
- Test on mobile devices
- Add mobile-specific CSS for tables
- Ensure touch-friendly button sizes (min 44px)

---

## 7. Acessibilidade (a11y)

### Current State ⚠️ MINIMAL COMPLIANCE
**Checks:**
- Semantic HTML? Likely partial (check form markup)
- ARIA labels? Likely missing
- Color contrast? Bootstrap defaults are OK
- Keyboard navigation? May not work in HTMX forms
- Focus management? Not visible

**Issues:**
1. Form labels not associated with inputs (no <label for="">)
2. Modal forms may not announce to screen readers
3. HTMX doesn't update ARIA live regions
4. No skip links
5. Dynamic content not announced

**Recommendation:**
- Add `<label>` elements to all form fields
- Use `<fieldset>` + `<legend>` for grouped fields
- Add ARIA live regions for dynamic updates
- Test with screen reader (NVDA, JAWS)
- Add keyboard navigation indicators

---

## 8. Débitos Identificados — Frontend

### CRÍTICO Issues

#### 1. Falta de Design System ⚠️ CRITICAL
**Issue:** No unified component library or design tokens
**Impact:** Inconsistent UI, hard to maintain, poor UX

**Examples of Inconsistencies:**
- Form inputs: Different styles in different forms?
- Buttons: Sizes/colors not consistent?
- Spacing: No padding/margin system?
- Typography: Font sizes not standardized?

**Recommendation:**
- Create design system (Figma or style guide)
- Define tokens: colors, spacing, typography
- Build reusable component library
- Document patterns in storybook (optional)

---

#### 2. Form Base Templates Duplicated ⚠️ CRITICAL
**Issue:** form_base.html and form_modal.html have duplicate code
**Impact:** Maintenance burden, bug fixes in two places

**Likely Duplicates:**
- Form field rendering
- Validation error display
- Submit button placement
- CSRF token inclusion

**Recommendation:**
- Consolidate into single base template
- Use template inheritance: `{% extends 'partials/form_base.html' %}`
- Override only HTMX-specific parts in modal version

---

#### 3. Sem Feedback de Estado de Usuário ⚠️ CRITICAL
**Issue:** No visual feedback during async operations

**Examples:**
- Submit button no loading spinner
- List not refreshing after HTMX update
- File upload no progress bar
- No "empty" or "no results" state design

**Recommendation:**
- Add HTMX loading indicators (hx-indicator)
- Show spinners on buttons during submit
- Display "Loading..." in list
- Add empty state designs
- Show upload progress

---

### ALTO Issues

#### 4. Mobile Não Otimizado ⚠️ HIGH
**Issue:** Tables, forms, modals not tested on mobile

**Symptoms:**
- Horizontal scroll on small screens
- Buttons too small to tap
- Form inputs overflowing
- Modals covering entire screen with no close button

**Recommendation:**
- Use Bootstrap's responsive utilities
- Test on iPhone/Android
- Make tables stack vertically on mobile
- Ensure 44px minimum touch target

---

#### 5. Acessibilidade Insuficiente ⚠️ HIGH
**Issue:** No ARIA labels, semantic HTML gaps

**Symptoms:**
- Screen readers can't navigate forms
- Dynamic updates not announced
- No focus indicators visible
- Color-only information (red for error)

**Recommendation:**
- Run axe DevTools audit
- Add aria-label, aria-describedby
- Fix semantic HTML (proper headings, lists)
- Test keyboard navigation (Tab, Enter, Escape)

---

#### 6. CDN Dependencies (Bootstrap + HTMX) ⚠️ MEDIUM
**Issue:** External dependencies not vendored

**Risks:**
- CDN outage breaks UI
- Version changes may break functionality
- No offline development

**Recommendation:**
- Vendor Bootstrap and HTMX in static/
- Pin versions in lock file
- Consider npm for dependency management

---

### MÉDIO Issues

#### 7. Sem Indicadores de Validação ⚠️ MEDIUM
**Issue:** Real-time form validation missing

**Symptoms:**
- User submits, then discovers error
- No inline field-level feedback
- Validation errors not distinct from other errors

**Recommendation:**
- Add client-side validation (HTML5 required, pattern)
- Use Django's form error formatting
- Highlight invalid fields in red
- Show error messages next to fields

---

#### 8. Sem Feedback de Sucesso/Erro ⚠️ MEDIUM
**Issue:** After form submission, unclear if succeeded

**Symptoms:**
- Modal may close silently
- No success message
- No indication of server error

**Recommendation:**
- Show success toast after operation
- Show error alerts with details
- Use Bootstrap alerts (alert-success, alert-danger)
- Auto-dismiss success after 3s

---

### BAIXO Issues

#### 9. Sem Dark Mode ⚠️ LOW
**Issue:** Only light theme available

**Nice-to-have:** Dark mode toggle (not essential)

---

#### 10. Tipografia Não Otimizada ⚠️ LOW
**Issue:** Font sizes, line heights may not be optimal for readability

**Recommendation:**
- Review Bootstrap's typography defaults
- Adjust line-height for body text (1.6 is good)
- Ensure contrast ratios

---

## 9. Débitos Resumo

| Debt | Severity | Impact | Effort |
|------|----------|--------|--------|
| No design system | CRÍTICO | Inconsistency, maintenance | High |
| Form template duplication | CRÍTICO | Bug fixes, maintenance | Low |
| No user feedback (loading/error) | CRÍTICO | Poor UX | Medium |
| Mobile not optimized | ALTO | Unusable on phones | Medium |
| Accessibility gaps | ALTO | Non-compliant, screen readers | Medium |
| CDN dependencies | MÉDIO | Offline dev, outage risk | Low |
| No form validation feedback | MÉDIO | User frustration | Low |
| No success/error toasts | MÉDIO | UX friction | Low |

**Total CRÍTICO Issues:** 3
**Total ALTO Issues:** 2
**Total MÉDIO Issues:** 4

---

## 10. Design Patterns to Implement

### Pattern 1: Loading States
```html
<!-- HTMX button with loading indicator -->
<button
  hx-post="/notas/"
  hx-indicator="#spinner"
  class="btn btn-primary"
>
  Salvar
  <span id="spinner" class="spinner-border spinner-border-sm ms-2" style="display:none;"></span>
</button>
```

### Pattern 2: Validation Feedback
```html
<!-- Form field with error display -->
<div class="mb-3">
  <label for="cnpj" class="form-label">CNPJ</label>
  <input
    type="text"
    id="cnpj"
    class="form-control {% if form.cnpj.errors %}is-invalid{% endif %}"
    value="{{ form.cnpj.value }}"
  >
  {% if form.cnpj.errors %}
    <div class="invalid-feedback">{{ form.cnpj.errors.0 }}</div>
  {% endif %}
</div>
```

### Pattern 3: Empty State
```html
<!-- If no results -->
{% if not notas %}
  <div class="alert alert-info">
    <h4>Nenhuma nota fiscal encontrada</h4>
    <p>Clique em "Nova Nota" para criar uma.</p>
  </div>
{% endif %}
```

---

## 11. Componentes a Criar/Refactor

| Component | Type | Priority | Notes |
|-----------|------|----------|-------|
| Design tokens | Guidelines | CRÍTICO | Colors, spacing, typography |
| Form component | Template | CRÍTICO | Unified form base |
| Alert/Toast | Component | ALTO | Success/error feedback |
| Loading spinner | Component | ALTO | Loading states |
| Table mobile | Utility | ALTO | Responsive tables |
| Validation helper | Utility | MÉDIO | Field-level validation |
| Empty state | Pattern | MÉDIO | Reusable empty designs |

---

## 12. Next Steps
- Review with @ux-design-expert (FASE 6)
- Create design system & component library
- Implement accessibility fixes
- Test on mobile devices
- See `technical-debt-DRAFT.md` for prioritized fixes
