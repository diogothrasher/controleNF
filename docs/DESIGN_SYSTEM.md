# SECON Design System

**Version:** 1.0
**Last Updated:** 2026-02-24
**Framework:** Bootstrap 5 + Custom Design Tokens

---

## Table of Contents

1. [Overview](#overview)
2. [Design Tokens](#design-tokens)
3. [Color Palette](#color-palette)
4. [Typography](#typography)
5. [Spacing](#spacing)
6. [Components](#components)
7. [Forms](#forms)
8. [Accessibility](#accessibility)
9. [Implementation Guide](#implementation-guide)

---

## Overview

The SECON Design System ensures **visual consistency**, **reusability**, and **maintainability** across the entire application. It is built on:

- **Bootstrap 5** — CSS framework foundation
- **CSS Custom Properties (Tokens)** — Single source of truth for design values
- **Consolidated Form Templates** — DRY principle for forms
- **Accessibility First** — WCAG 2.1 AA compliance

### Core Files

| File | Purpose |
|------|---------|
| `/static/css/design-tokens.css` | Design tokens (colors, spacing, typography) |
| `/templates/partials/form_base.html` | Master form template (non-modal) |
| `/templates/partials/form_modal.html` | Modal form wrapper (inherits form_base) |
| `/templates/partials/form_field.html` | Single field component |
| `/templates/base.html` | Master layout template |

---

## Design Tokens

Design tokens are CSS custom properties defined in `/static/css/design-tokens.css`. They ensure consistency and enable easy theming.

### Using Tokens in CSS

```css
.my-component {
  color: var(--color-text);
  background-color: var(--color-background);
  padding: var(--spacing-md);
  font-size: var(--font-size-base);
  border: 1px solid var(--color-border);
}
```

### Token Categories

| Category | Prefix | Example |
|----------|--------|---------|
| Colors | `--color-` | `--color-primary`, `--color-danger` |
| Spacing | `--spacing-` | `--spacing-md`, `--spacing-lg` |
| Typography | `--font-` | `--font-size-base`, `--font-weight-bold` |
| Components | `--{component}-` | `--button-padding-y`, `--form-control-padding` |
| Shadows | `--shadow-` | `--shadow-md`, `--shadow-lg` |

### Theme Support

The design system now supports two visual themes without changing page structure:

- `light` (default)
- `dark`

Theme activation is controlled by the `data-theme` attribute on the root document and persisted in browser `localStorage` under `secon-theme`.

```html
<html data-theme="dark">
```

This allows gradual dark-mode adoption while preserving the existing Bootstrap + template structure.

---

## Color Palette

### Primary Colors

| Token | Value | Usage |
|-------|-------|-------|
| `--color-primary` | #0d6efd | Primary action, CTA buttons, links |
| `--color-primary-light` | #e7f1ff | Light backgrounds, hover states |
| `--color-primary-dark` | #0a58ca | Dark hover/focus states |

### Semantic Colors

| Intent | Token | Value |
|--------|-------|-------|
| **Success** | `--color-success` | #198754 |
| **Danger** | `--color-danger` | #dc3545 |
| **Warning** | `--color-warning` | #ffc107 |
| **Info** | `--color-info` | #0dcaf0 |

### Neutral Colors

| Usage | Token | Value |
|-------|-------|-------|
| **Text** | `--color-text` | #212529 |
| **Muted** | `--color-text-muted` | #6c757d |
| **Border** | `--color-border` | #dee2e6 |
| **Background** | `--color-background` | #f8f9fa |
| **White** | `--color-white` | #ffffff |
| **Black** | `--color-black` | #000000 |

### Usage Examples

```html
<!-- Success alert -->
<div class="alert" style="background-color: var(--color-success-light); color: var(--color-success);">
  ✓ Operação realizada com sucesso
</div>

<!-- Danger button -->
<button class="btn" style="background-color: var(--color-danger);">Deletar</button>

<!-- Muted text -->
<p style="color: var(--color-text-muted);">Texto secundário</p>
```

---

## Typography

### Font Families

| Usage | Token | Font Stack |
|-------|-------|-----------|
| **Body** | `--font-family-base` | -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, ... |
| **Monospace** | `--font-family-mono` | SFMono-Regular, Menlo, Monaco, ... |

### Font Sizes

| Usage | Token | Size |
|-------|-------|------|
| **Heading 1** | `--font-size-4xl` | 36px |
| **Heading 2** | `--font-size-3xl` | 30px |
| **Heading 3** | `--font-size-2xl` | 24px |
| **Large** | `--font-size-lg` | 18px |
| **Base** | `--font-size-base` | 16px |
| **Small** | `--font-size-sm` | 14px |
| **Extra Small** | `--font-size-xs` | 12px |

### Font Weights

| Usage | Token | Weight |
|-------|-------|--------|
| **Light** | `--font-weight-light` | 300 |
| **Normal** | `--font-weight-normal` | 400 |
| **Semibold** | `--font-weight-semibold` | 600 |
| **Bold** | `--font-weight-bold` | 700 |

### Line Heights

| Usage | Token | Value |
|-------|-------|-------|
| **Tight** | `--line-height-tight` | 1.25 |
| **Normal** | `--line-height-normal` | 1.5 |
| **Relaxed** | `--line-height-relaxed` | 1.75 |

### Typography Examples

```html
<!-- Heading with design token -->
<h2 style="
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  line-height: var(--line-height-tight);
">
  Página de Notas Fiscais
</h2>

<!-- Body text -->
<p style="
  font-size: var(--font-size-base);
  line-height: var(--line-height-normal);
  color: var(--color-text);
">
  Conteúdo do parágrafo
</p>
```

---

## Spacing

The spacing scale is based on **8px base unit** for consistency.

| Token | Pixels | Usage |
|-------|--------|-------|
| `--spacing-xs` | 4px | Small gaps, minimal padding |
| `--spacing-sm` | 8px | Form label margins, small gaps |
| `--spacing-md` | 16px | Standard padding, form fields |
| `--spacing-lg` | 24px | Card padding, section spacing |
| `--spacing-xl` | 32px | Large sections |
| `--spacing-2xl` | 48px | Page sections |
| `--spacing-3xl` | 64px | Major layout divisions |

### Gap Scale (for grid/flex)

| Token | Value | Usage |
|-------|-------|-------|
| `--gap-xs` | 0.5rem (8px) | Tight grid spacing |
| `--gap-sm` | 1rem (16px) | Standard grid spacing |
| `--gap-md` | 1.5rem (24px) | Comfortable spacing |
| `--gap-lg` | 2rem (32px) | Spacious layouts |

### Spacing Examples

```html
<!-- Padding with tokens -->
<div style="padding: var(--spacing-lg);">
  Card content
</div>

<!-- Margin with tokens -->
<button style="margin-bottom: var(--spacing-md);">
  Submit
</button>

<!-- Flex gap with tokens -->
<div style="display: flex; gap: var(--gap-md);">
  <button>Button 1</button>
  <button>Button 2</button>
</div>
```

---

## Components

### Forms

#### Form Base Template

**Location:** `/templates/partials/form_base.html`

**Features:**
- Single source of truth for all forms
- Error handling (form-level + field-level)
- Responsive grid layout
- Accessibility first (labels, ARIA)
- Loading state indicators

**Usage:**

```html
<!-- As include in full-page form -->
{% include "partials/form_base.html" %}

<!-- As include with context -->
{% include "partials/form_base.html" with submit_label="Criar" cancel_url="/back/" %}
```

#### Form Field Component

**Location:** `/templates/partials/form_field.html`

**Features:**
- Single-field rendering
- Handles: text, email, number, date, select, checkbox, textarea
- Error display (inline, red text)
- Help text support
- Required indicator (red asterisk)

**Usage:**

```html
{% for field in form.visible_fields %}
  {% include "partials/form_field.html" with field=field %}
{% endfor %}
```

#### Modal Form

**Location:** `/templates/partials/form_modal.html`

**Features:**
- Bootstrap modal wrapper
- HTMX integration (hx-post, hx-target)
- Loading spinner on submit
- Inherits from form_base.html (DRY)

**Usage:**

```html
<!-- Triggered by HTMX from button -->
<button hx-get="/notas/criar/" hx-target="#modal">
  Nova Nota
</button>

<!-- Modal container -->
<div id="modal"></div>
```

### Buttons

| Class | Usage | Color |
|-------|-------|-------|
| `.btn .btn-primary` | Primary actions, CTA | Blue |
| `.btn .btn-secondary` | Secondary actions | Gray |
| `.btn .btn-outline-secondary` | Outline buttons, Cancel | Transparent |
| `.btn .btn-danger` | Destructive actions (delete) | Red |
| `.btn .btn-success` | Positive actions | Green |

### Cards

**Basic Card:**
```html
<div class="card" style="padding: var(--card-padding);">
  Card content here
</div>
```

**Card with Title:**
```html
<div class="card">
  <div class="card-header">
    <h5>Card Title</h5>
  </div>
  <div class="card-body">
    Content here
  </div>
</div>
```

### Alerts

| Class | Usage | Color |
|-------|-------|-------|
| `.alert .alert-success` | Success messages | Green |
| `.alert .alert-danger` | Error messages | Red |
| `.alert .alert-warning` | Warnings | Yellow |
| `.alert .alert-info` | Information | Blue |

**Example:**
```html
<div class="alert alert-danger alert-dismissible fade show" role="alert">
  <strong>Erro!</strong> Ocorreu um problema ao salvar.
  <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
</div>
```

---

## Forms

### Form Layout

Forms use a **responsive 2-column grid** on desktop (Bootstrap `col-md-6`):

```html
<div class="row g-3">
  <div class="col-md-6">
    <label class="form-label">Field 1</label>
    <input class="form-control" type="text">
  </div>
  <div class="col-md-6">
    <label class="form-label">Field 2</label>
    <input class="form-control" type="text">
  </div>
  <div class="col-12">
    <!-- Full-width field -->
    <label class="form-label">Full Width Field</label>
    <textarea class="form-control"></textarea>
  </div>
</div>
```

### Form Controls

All form controls use consistent styling from `design-tokens.css`:

**Input Focus State:**
- Border color: `--form-control-focus-border-color` (primary blue)
- Shadow: `--form-control-focus-shadow` (light blue glow)
- Outline: None (shadow provides focus indicator)

**Accessibility:**
- All inputs have associated `<label>` with `for` attribute
- Error messages have `role="alert"`
- Required fields marked with red asterisk
- Help text in `<small>` with `class="text-muted"`

### Form Validation

**Error Display:**
```html
{% if field.errors %}
  <div class="invalid-feedback d-block" role="alert">
    {{ field.errors.0 }}
  </div>
{% endif %}
```

**Help Text:**
```html
{% if field.help_text %}
  <small class="form-text text-muted d-block mt-1">
    {{ field.help_text|safe }}
  </small>
{% endif %}
```

---

## Accessibility

### WCAG 2.1 AA Compliance

#### Color Contrast
- Text on background: **4.5:1 ratio minimum**
- Large text (18px+): **3:1 ratio minimum**
- All tokens designed to meet this standard

#### Focus Indicators
- Visible focus outline: **3px solid primary color**
- Outline offset: **2px**
- Applied to: buttons, links, inputs, selects

#### Semantic HTML
- All form inputs have `<label>` elements
- Buttons use `<button>` tags (not `<a>` or `<div>`)
- Lists use `<ul>` or `<ol>`
- Headings use `<h1>-<h6>` in order

#### ARIA Labels
- Modals have titles
- Alerts have `role="alert"`
- Errors marked with `role="alert"`
- Live regions use `aria-live="polite"`

### Touch Targets

All interactive elements meet **WCAG AAA**:
- Minimum size: **44px x 44px**
- Applied via: `--button-min-height`, `--button-min-width`

### Keyboard Navigation

- Tab through all interactive elements
- Enter to submit forms
- Escape to close modals
- No keyboard traps

---

## Implementation Guide

### Adding New Components

1. **Define Tokens** → Update `/static/css/design-tokens.css`
2. **Create Template** → Add to `/templates/partials/`
3. **Document** → Update this guide
4. **Test** → Verify responsive, accessible, consistent

### Updating Design

1. **Change Token Value** (not individual CSS)
   ```css
   /* Before (inconsistent) */
   .button { padding: 10px 20px; }
   .card { padding: 10px; }

   /* After (tokens) */
   .button { padding: var(--button-padding-y) var(--button-padding-x); }
   .card { padding: var(--card-padding); }
   ```

2. **Update Token** → Changes propagate everywhere
   ```css
   :root {
     --button-padding-x: 1.5rem; /* Changed from 1rem */
   }
   ```

### Testing Checklist

- [ ] Visual consistency (colors, spacing, typography)
- [ ] Responsive (desktop, tablet, mobile)
- [ ] Accessible (keyboard nav, screen reader, contrast)
- [ ] Performance (no layout shifts, smooth transitions)
- [ ] Cross-browser (Chrome, Firefox, Safari, Edge)

---

## Examples

### Complete Form Example

```html
<form method="POST" class="form">
  {% csrf_token %}

  {# Form-level errors #}
  {% if form.non_field_errors %}
    <div class="alert alert-danger">
      {{ form.non_field_errors }}
    </div>
  {% endif %}

  {# Fields in grid #}
  <div class="row g-3">
    {% for field in form.visible_fields %}
      {% include "partials/form_field.html" with field=field %}
    {% endfor %}
  </div>

  {# Buttons #}
  <div class="mt-4 d-flex gap-2">
    <button type="submit" class="btn btn-primary">
      Salvar
    </button>
    <a href="javascript:history.back()" class="btn btn-outline-secondary">
      Cancelar
    </a>
  </div>
</form>
```

### Custom Component with Tokens

```css
.my-card {
  padding: var(--spacing-lg);
  background-color: var(--color-white);
  border: 1px solid var(--color-border);
  border-radius: 0.25rem;
  box-shadow: var(--shadow-md);
}

.my-card h3 {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  margin-bottom: var(--spacing-md);
  color: var(--color-text);
}

.my-card p {
  font-size: var(--font-size-base);
  line-height: var(--line-height-normal);
  color: var(--color-text-muted);
}
```

---

## References

- **Bootstrap 5 Docs:** https://getbootstrap.com/docs/5.3/
- **Design Tokens:** https://www.figma.com/best-practices/intro-to-design-tokens/
- **WCAG 2.1 Guidelines:** https://www.w3.org/WAI/WCAG21/quickref/
- **CSS Custom Properties:** https://developer.mozilla.org/en-US/docs/Web/CSS/--*

---

**Last Updated:** 2026-02-24
**Maintained by:** Development Team
**Version:** 1.0
