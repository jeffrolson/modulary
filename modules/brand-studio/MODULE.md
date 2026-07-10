---
slug: brand-studio
summary: "Per-tenant brand customization, logos, color palette, typography, optional custom CSS, email branding, with safe constraints and preview."
category: "Content & Branding"
tags: [branding, white-label, theming, logo, colors, typography]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Brand Studio

## Identity

- **Slug:** `brand-studio`
- **Category:** Content & Branding
- **Tags:** branding, white-label, theming, logo, colors, typography
- **One-line purpose:** Per-tenant brand customization, logos, color palette, typography, optional custom CSS, email branding, with safe constraints and preview.

---

## What this module provides

- Logo management
  - Upload light-mode logo, dark-mode logo, square favicon, app icon (multiple sizes for PWA / native shells)
  - SVG preferred (with raster fallback); auto-generate thumbnails
  - Brand-mark vs. wordmark distinction (used in different layout contexts)
- Color palette
  - Semantic tokens: primary, secondary, accent, success, warning, error, info, surface, background, text, muted
  - Light + dark mode variants for each
  - Auto-contrast checker (WCAG AA / AAA) with warnings
  - Generate full palette from one anchor color (helper, optional)
- Typography
  - Font family selection (curated list + a hosted font service + self-hosted upload)
  - Heading scale (H1–H6) and body settings
  - Letter spacing, line height, weight defaults
- Custom CSS (advanced)
  - Inline custom CSS with safety constraints (sandboxed selectors, no `@import` of external, no JS via `expression()`)
  - Linter + preview before apply
  - Configurable: enabled per plan tier (e.g., only Pro+ tenants)
- Email branding
  - Header/footer template, accent color, logo placement
  - Preview rendered email across major webmail, desktop, and mobile clients
  - Per-template overrides for transactional vs. marketing emails
- Public surface branding
  - Apply theme to public pages (subscribe forms, feature requests, demo request, etc.)
  - Configurable: white-label level (light branding / full white-label with no platform mention)
- Asset library
  - Reusable assets per tenant (illustrations, icons, hero images)
  - Tagged + searchable
- Versioning + preview
  - Save brand versions (named, datestamped)
  - Preview before publishing
  - Roll back to any prior version
  - Compare two versions side-by-side
- Per-tenant overrides
  - Platform defaults → tenant overrides (only the deltas are stored)
  - Inheritance visualization (admin sees which values are inherited vs. overridden)
- Export
  - Brand kit export (logos at multiple sizes, palette as CSS/SCSS/JSON, type tokens)
  - Useful for tenant to share with third parties or external designers

---

## Public surface

- All public-facing surfaces consume the brand tokens, subscribe forms, feature-request roadmap, demo request page, branded emails, custom domains
- White-label option: hide platform branding entirely (per tenant, per plan)

---

## Admin surface

- Brand editor (live preview of common UI elements as colors / fonts / logos are changed)
- Token explorer (browse all semantic tokens with derived values)
- Email template preview pane
- Version history with diff visualization
- Settings: white-label level, custom CSS enabled, allowed font sources

---

## Settings

- Toggle: custom CSS allowed (default: off, opt-in per plan)
- Configurable: allowed font sources (system / hosted font service / self-hosted only)
- Configurable: white-label level (none / light / full)
- Configurable: minimum contrast ratio (default: WCAG AA 4.5:1)
- Toggle: enforce contrast at save time (default: warn, do not block)
- Configurable: max asset upload size (default: 5MB)
- Configurable: brand version retention (default: keep last 20)

---

## Roles & permissions

- **Tenant owner / admin:** full brand editing for their tenant
- **Designer (custom role):** brand editing but cannot delete the live brand version
- **Platform owner:** access to platform-default brand and any tenant's brand for support
- **End user:** no access; consumes the brand as rendered output

---

## Platform interactions

### Events emitted
- `brand.updated`, payload includes tenant ID, changed tokens.
- `brand.version_published`, payload includes version name, prior version ID.
- `brand.rolled_back`
- `brand.asset_uploaded`
- `brand.custom_css_applied`, useful for security review.

### Events consumed
- `tenant.created` (from `tenant-management`), auto-initializes tenant brand from platform default.
- `tenant.deleted`, cascades brand assets per retention policy.

### Hard dependencies
- A storage backend for asset uploads (managed object storage or local disk).

### Soft dependencies
- `tenant-management`, for per-tenant branding scope; without it, brand is platform-wide singleton.
- `audit-log`, for tracking brand changes (compliance with brand-consistency policies).
- `content-management`, for branded content pages.
- `marketing-campaigns`, consumes email branding tokens.

### Shared entities
- Owns `brand`, `brand_version`, `brand_asset`.

---

## Considerations & edge cases

### Other considerations

- **Custom CSS injection risk:** the highest-leverage attack surface in the whole module. Sandboxing must prevent style spillover into platform-only UI (the admin portal itself shouldn't break if a tenant's CSS targets `body { display: none }`). Use a CSS namespace per tenant or `:where()` selectors.
- **Token-vs-class tension:** the application UI must reference semantic tokens (e.g., `var(--primary)`) not hardcoded values, or the brand system doesn't affect rendered output. This is a long-standing refactor cost, easier on greenfield.
- **Light/dark consistency:** if a tenant only customizes light mode, dark mode breaks. Default to derive-dark-from-light with manual override allowed.
- **Email rendering across clients:** the preview must be honest, rendering varies sharply across desktop and webmail clients. Optionally integrate with an email-rendering preview service.
- **Logo aspect ratio surprises:** logos in the wild come in many aspect ratios; layout must handle wide, tall, and square gracefully. Define a max bounding box per placement and downscale.
- **Brand drift over time:** tenants tinker, and brand consistency erodes. Version history + admin notes on each version helps maintain narrative.
- **Accessibility:** the contrast checker should be on-by-default; tenants picking brand colors without it will produce inaccessible UIs. Warn but don't block (block creates friction).
- **Asset storage costs:** large logo files and asset libraries can balloon costs; enforce file-size limits and use server-side image optimization.
- **Font licensing:** uploaded fonts may have licensing terms the platform must respect; surface a checkbox attestation on upload.
- **PWA / native shell branding:** if the platform has a native or PWA presence, brand tokens must propagate into those layers (app icons, splash screens, manifest).
- **White-label compliance:** removing platform branding entirely may have legal implications (e.g., who the user thinks they're contracting with). Coordinate with `legal`.

---

## Configuration variables

- **Storage backend**, for logo and asset uploads
- **CDN**, for serving assets
- **Allowed font sources**
- **Custom CSS sandboxing strategy**, e.g., namespace selectors, shadow DOM, iframe
- **Email preview service**, built-in, an external email-rendering preview service, or none
- **Default platform brand tokens**, the starting point for each new tenant

---

## Out of scope

- Authentication branding (login pages), typically owned by the auth provider; this module exports the tokens for the auth provider to consume.
- The actual rendering engine, `brand-studio` produces tokens and assets; the application consumes them.
- Domain / DNS management for vanity domains, separate concern; `tenant-management` typically owns that.
- A full marketing-site builder, this is for the application's branding, not for building external sites.
- Image editing tools (cropping, filters, retouching), out of scope; uploads go to an external editor first.
- A/B testing of brand variants, separate concern.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Should custom CSS be enabled at v1, or token-only?
2. If custom CSS is allowed, what's the sandboxing approach, namespace selectors, shadow DOM, iframe?
3. What CDN serves the uploaded assets?
4. Multi-tenant per-tenant brand, or platform-wide singleton brand?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
