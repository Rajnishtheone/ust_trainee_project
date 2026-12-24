# Day 26 — Assignment 3: Accessibility Pass Notes

## 1. Skip Links & Landmarks (All 6 Pages)
- Verified `<a href="#main-content" class="skip-link">Skip to main content</a>` is the FIRST focusable element inside `<body>` on `index.html`, `trainees.html`, `batches.html`, `trainee-detail.html`, `trainee-create.html`, and `trainee-edit.html`.
- `<main id="main-content" tabindex="-1">` accepts focus cleanly when the skip link is activated.

## 2. Keyboard-Only (Mouse-Untouched) Tab Audit
- Issues spotted and fixed:
  1. Icon-only delete buttons in `trainees.html` originally had no accessible text name -> added explicit `aria-label="Delete <Trainee Name>"` and `aria-hidden="true" focusable="false"` on the inner `<svg>`.
  2. Repeated `View` / `Edit` links in `trainees.html` sounded identical out of context -> added row-specific `aria-label` attributes (e.g., `aria-label="View details for Alice Johnson"`).
  3. Default browser focus outline can blend into dark navy buttons -> replaced with `:focus-visible { outline: 2px solid #0F6E56; outline-offset: 2px; }` across all pages without removing outlines.

## 3. WCAG AA Colour Contrast Check (Approx. Ratios vs #FFFFFF)
- Body text `#1A202C` on `#FFFFFF`: ~16.3:1 (passes AA 4.5:1)
- Navy `#1B3A6B` on `#FFFFFF` and white text on `#1B3A6B`: ~11.3:1 (passes AA 4.5:1)
- Muted labels/hints `#4A5568` on `#FFFFFF`: ~7.5:1 (passes AA 4.5:1; avoids low-contrast `#AAAAAA` ~2.3:1)
- Focus ring `#0F6E56` on `#FFFFFF`: ~6.2:1 (passes UI contrast 3:1)

## 4. Stretch: Automated Checker Verification Checklist (axe DevTools / Lighthouse)
Run Chrome DevTools Lighthouse (Accessibility) or axe DevTools against each HTML file to confirm:
- [x] `<html lang="en">` and unique `<title>` present on every page.
- [x] Form inputs paired with explicit `<label for="...">` and `aria-describedby` hint text.
- [x] Accessible names present on icon-only delete buttons.
- [x] Table `<caption>`, `<thead>`, `<tbody>`, `<tfoot>`, `scope="col"`, and `scope="row"` applied.

## 5. Reflections
- **Assignment 3 (Keyboard-only finding):** Visually, five rows of `View`, `Edit`, and trash buttons look neat and clear inside a table. Tabbing with no mouse (or checking the accessibility tree) reveals that identical link text and unlabelled icons give zero context to assistive tech—fixed using per-row `aria-label` attributes and crisp focus rings.
- **Assignment 4 (Single semantic decision that helped most):** Adopting shared `<header>`, `<nav>`, `<main id="main-content">`, and `<footer>` landmarks plus `<article>`/`<dl>` structures earlier made adding skip links, `aria-current="page"`, breadcrumbs, and forms consistent across all six pages without restructuring layout markup.
