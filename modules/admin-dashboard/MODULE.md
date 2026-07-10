---
slug: admin-dashboard
summary: "Composite landing view assembling summary widgets contributed by other modules, the first screen an admin sees after login."
category: "Operations"
tags: [dashboard, composition, widgets, overview, landing, summary]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Admin Dashboard

> **Note:** This is a **composition pattern**, not a standalone module. It documents how to assemble a landing dashboard from summary widgets exposed by other modules. The "build" effort lives mostly in (a) the widget framework defined here and (b) tiny widget contributions inside each other module's UI layer. Treat the `MODULE.md` like the other modules so the discovery skill picks it up, but expect the integration work to span every contributing module.

## Identity

- **Slug:** `admin-dashboard`
- **Category:** Operations
- **Tags:** dashboard, composition, widgets, overview, landing, summary
- **One-line purpose:** Composite landing view assembling summary widgets contributed by other modules, the first screen an admin sees after login.

---

## What this module provides

- Widget framework
  - A standard widget interface that any module can implement
  - Widget metadata: title, category, supported sizes (1x1, 2x1, 2x2, 4x2), default size, refresh interval, supported filters
  - Widget data contract: each widget exposes a data endpoint that returns its current state
  - Widget rendering layer: handles loading, error, empty, and stale states uniformly
- Layout management
  - Configurable grid (configurable column count per breakpoint)
  - Drag-and-drop arrangement
  - Resize widgets (within supported sizes)
  - Save layouts per admin
  - Shared layouts (admin can publish a layout for the team)
  - Default layout per role
- Filters bar
  - Global filters that apply to all widgets that support them: date range, tenant (in multi-tenant projects), user segment
  - Per-widget filter overrides
  - "Compare to previous period" toggle
- Widget catalog
  - Browse available widgets contributed by installed modules
  - Add widgets to layout
  - Preview before adding
- Refresh + freshness
  - Per-widget refresh intervals
  - Manual refresh per widget or full-layout
  - Stale-data indicator when a widget hasn't refreshed within expected interval
- Notifications + alerts (optional)
  - Alert widgets surface anomalies and overdue items aggregated from other modules
  - Click-through to the underlying module for action
- Export + print
  - Export current layout as PDF (with timestamp + filter context)
  - Schedule periodic PDF email (delegates to `marketing-campaigns` or transactional mailer)

---

## Widget contract (what each contributing module implements)

Each contributing module exposes one or more widgets via a standard interface:

```
Widget Metadata:
- id: <module-slug>.<widget-name>
- title: Human-readable
- category: <module-category>
- sizes_supported: ['1x1', '2x1', '2x2', '4x2']
- default_size: '2x1'
- refresh_interval_seconds: 60 | 300 | 3600 | manual
- supported_global_filters: ['date_range', 'tenant', 'user_segment']
- requires_permission: <role or permission>

Widget Data Endpoint:
- Returns: { title, primary_value, secondary_values[], trend[], status, last_updated, drill_through_url }
- "status" indicates: ok, warning, critical, no_data
```

The widget framework consumes this contract and renders consistently. Each module's contribution is small, typically a few summary queries and a JSON shape.

---

## Example widgets contributed by other modules

Read this as illustrative, not exhaustive. Each contributing module decides what surfaces.

| Source module | Example widgets |
|---|---|
| `user-management` | Total users (with trend), active in last 7d, stale accounts count, new signups this week |
| `subscribers` | MRR (paying mode), churn rate this month, trial conversion %, top plans by revenue |
| `audit-log` | Recent critical events, after-hours admin activity, anomaly summary |
| `feedback` | New feedback this week, sentiment trend, unresponded > 7d count |
| `feature-requests` | Top requests by votes, requests in `in-progress`, recently shipped |
| `engagement-analytics` | DAU/MAU sparkline, top features by adoption, retention curve snapshot |
| `tenant-management` | Total tenants, trials expiring this week, suspended count, MAU per tenant top-5 |
| `demo-requests` | Open pipeline value, time-to-respond average, win rate this month |
| `regulatory-monitor` | Unreviewed changes count, tenants with overdue acknowledgments |
| `marketing-campaigns` | Recent campaign performance, suppression-list growth, deliverability score |
| `content-management` | Scheduled-to-publish next 7d, content pending review |
| `brand-studio` | Active brand version per tenant top-5, recent brand changes |
| `service-provider-directory` | Pending applications, inquiries this week, top-rated providers |
| `impersonate` | Recent impersonation sessions, average session duration |

---

## Public surface

None. This is an admin-only composition.

---

## Admin surface

- The dashboard itself (typically the landing page on admin login)
- Layout editor (toggle between view + edit modes)
- Widget catalog (modal for browsing and adding widgets)
- Global filter bar at top

---

## Settings

- Configurable: default layout per role
- Configurable: max widgets per layout (to prevent overload)
- Configurable: global refresh policy
- Toggle: enable scheduled PDF export
- Configurable: alert widget thresholds (when alert widgets become visible)

---

## Roles & permissions

- **Admin:** view + customize personal layout
- **Senior admin / platform owner:** publish shared layouts as defaults for roles
- **Read-only role:** view default layout, cannot customize
- Each widget enforces its own `requires_permission`, widgets the role can't see are hidden in the catalog

---

## Platform interactions

### Events emitted
- `dashboard.layout_saved`
- `dashboard.widget_added`
- `dashboard.widget_removed`
- `dashboard.layout_published`, shared as default for a role.
- `dashboard.exported`, when PDF or scheduled export is generated.

### Events consumed
- None directly. The dashboard reads widget data via the widget contract, not via events.

### Hard dependencies
- At least one contributing module that implements the widget contract. With zero widgets, the dashboard is empty.

### Soft dependencies
- Every other module is a soft contributor; the more installed, the richer the dashboard.

### Shared entities
- Owns `dashboard_layout`. References every contributing module's data via their widget endpoints.

---

## Considerations & edge cases

### Other considerations

- **Widget query load:** with N widgets and M concurrent admins, the dashboard becomes a fan-out query problem. Cache aggressively at the widget level; expose refresh time so admins know what's stale.
- **Default-layout politics:** "what's on the default dashboard" becomes a turf war between modules. Define the default carefully and revisit quarterly.
- **Permission-trimmed catalog:** widgets the current user can't see should not even appear in the catalog (otherwise the catalog becomes a privilege-leak via metadata).
- **Empty-state UX:** the first dashboard view a new admin sees should not be blank. Provide a meaningful default.
- **Performance budget:** dashboard load time is judged in seconds, not milliseconds. Set a budget (e.g., 1.5s P95) and enforce it via widget contracts (each widget must respond within N ms or surface a stale indicator).
- **Tenant-scoped widgets in single-tenant view:** in multi-tenant platforms, the global filter "Tenant: all" creates expensive aggregate queries. Default to "Tenant: current" or "Tenant: top-10 by MAU" to keep queries cheap.
- **Mobile layout:** the same widget grid won't work on mobile. Define stacked-column behavior per widget.
- **Accessibility:** drag-and-drop must have keyboard alternatives; screen readers need announcements when layout changes.
- **Widget framework versioning:** as the contract evolves, contributing modules must keep pace. Version the contract; reject widgets that don't satisfy the current version with a clear migration guide.
- **Stale-while-revalidate:** widgets should display last-known value with a "refreshing" indicator rather than going blank on refresh. Better UX, lower perceived latency.
- **Print/PDF fidelity:** PDFs of dashboards are common for board reporting. Reserve effort here if the audience demands it.

---

## Configuration variables

- **Grid library / framework**
- **Cache layer**, for widget data caching
- **Refresh-policy defaults**
- **PDF rendering provider**, a headless-browser renderer or an external rendering service
- **Default layouts per role**

---

## Out of scope

- The widget data itself, each contributing module owns its widget logic.
- BI / advanced analytics, `engagement-analytics` is the deeper analytics surface; the dashboard is a quick-glance overview.
- Real-time streaming dashboards (live tick-by-tick), out of v1; periodic refresh is the model.
- Embedded external BI dashboards (third-party analytics iframes), possible as a "widget type" but separate concern.
- A user-facing (non-admin) dashboard, different concern entirely; could be a sibling pattern.
- Dashboard sharing across organizations, internal to the tenant.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which contributing modules from the library will be installed at project launch? (Determines which widgets exist.)
2. What's the frontend grid-layout library (an existing library or custom)?
3. Global refresh policy, real-time, hourly, or daily?
4. Should scheduled PDF export be in v1 scope?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
