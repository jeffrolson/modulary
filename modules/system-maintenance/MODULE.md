---
slug: system-maintenance
summary: "Schedule, communicate, and enforce planned-maintenance windows and unplanned incidents, with status banners, read-only mode, notifications, and a public status page."
category: "Operations"
tags: [maintenance, downtime, status-page, incidents, banners, read-only-mode]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: System Maintenance

## Identity

- **Slug:** `system-maintenance`
- **Category:** Operations
- **Tags:** maintenance, downtime, status-page, incidents, banners, read-only-mode
- **One-line purpose:** Schedule, communicate, and enforce planned-maintenance windows and unplanned incidents, with status banners, read-only mode, notifications, and a public status page.
- **Related modules:** `status-page` (overlaps ~40% on incident tracking + public status surface + email notifications). **Boundary:** `system-maintenance` is **planned enforcement**, scheduled windows, read-only mode, lockdown, allowlist bypass, in-app banners. `status-page` is **reality reporting**, probe-driven detection of actual system state. They compose: this module emits `maintenance.started`, which `status-page` displays as a known planned event. If both modules are installed, prefer letting `status-page` own the public uptime page + probe pipeline, and let this module own the scheduling + enforcement + in-app banner. Read both MODULE.md files before integrating either.

---

## What this module provides

- Maintenance window scheduling
  - Schedule a maintenance window: start time, end time, time zone, expected duration, affected components
  - Recurring windows (e.g., "every Sunday 2–4 AM UTC")
  - Severity / impact level: `informational` / `minor` (partial degradation) / `major` (significant degradation) / `critical` (full outage)
  - Per-tenant scope (this maintenance affects all tenants, a subset, or one), defaults to platform-wide
  - Configurable lead-time for advance notification (default: 7 days, 24 hours, 1 hour reminders)
- Incident tracking (unplanned)
  - Open an incident: severity, affected components, status (`investigating` → `identified` → `monitoring` → `resolved`), first-detected timestamp
  - Update stream: timestamped admin posts describing what's happening, posted to the public status page
  - Post-mortem field (markdown) attached after resolution
  - Auto-detection hook: external monitoring systems (e.g., uptime monitors, alerting services) can open incidents via webhook
- Maintenance modes
  - **Full lockdown**, end-user surfaces refuse all traffic; static maintenance page is served
  - **Read-only**, end users can browse but cannot mutate; mutating endpoints return a standard "maintenance in progress" response
  - **Degraded**, specific features marked unavailable; the rest of the platform functions normally (feature-flag style)
  - **Soft warning**, full functionality but a persistent banner alerts users
  - Mode chosen per maintenance window; can change mid-window
- Status banner system
  - Configurable banner per maintenance window: copy, severity color, dismissibility, surface targeting (header, footer, modal, both)
  - Countdown timer to next phase ("Maintenance starts in 1h 23m", "Maintenance ends in 14m")
  - Per-tenant override (some tenants see different copy or no banner at all)
  - Auto-clear when window ends
- Public status page
  - Current system status (operational / minor / major / outage)
  - Active maintenance windows + active incidents listed with status updates
  - 90-day historical view (rolling) with uptime percentages per component
  - Subscribe-to-updates form (email + webhook + RSS)
  - Configurable: public URL, branding (consumed from `brand-studio`), custom domain support
- Notifications
  - Pre-maintenance reminders to subscribed end users (configurable cadence: 7d / 24h / 1h / 5m)
  - Maintenance start notification
  - Maintenance end notification + brief summary
  - Incident open notification
  - Incident status-update notification (configurable: every update or major-status only)
  - Incident resolved notification
  - Channels: email, in-app banner (handled here), webhook to subscriber endpoints, RSS feed
- Admin controls
  - One-click "enter maintenance mode now" (skip the scheduling step for emergencies)
  - One-click "end maintenance now" (early-end override)
  - Status-page editor (markdown updates posted live to the public page)
  - Affected-components selector (pick from a configured component list: API, web app, mobile app, integrations, individual modules)
  - Test mode (run a maintenance window in test, banners appear to admins only, real users unaffected)
- Allowlist bypass
  - Specific roles or specific users can be allowlisted to bypass maintenance mode entirely (e.g., on-call engineers, super-admins debugging the issue)
  - Allowlist changes are audit-logged
- Component catalog
  - Configurable list of platform components shown on the status page
  - Per-component status: operational / degraded / partial outage / major outage
  - Component dependencies (if component A depends on B, B going down marks A degraded automatically)
- Reports
  - Monthly uptime per component
  - Incident MTTR (mean time to resolution)
  - Maintenance-window frequency / duration trends
  - Subscriber growth on the status page

---

## Public surface

- Maintenance banner on end-user-facing surfaces (configurable placement, severity color, copy, countdown)
- Static maintenance page during full-lockdown mode
- "Maintenance in progress" responses from mutating endpoints during read-only mode
- Public status page (configurable URL, optionally on a custom domain)
- Status-page subscription form
- RSS feed of status updates
- Outgoing notification emails about scheduled maintenance and active incidents

---

## Admin surface

- Maintenance schedule (list + calendar views of upcoming, active, past windows)
- Incident list (active + resolved)
- Compose-window form: severity, mode, components affected, schedule, copy
- Compose-incident form: severity, components, opening update
- Live status-update composer for active incidents
- Component catalog editor
- Subscriber list (people subscribed to status updates)
- Allowlist manager
- Settings panel (lead-time defaults, notification channels, branding)

---

## Settings

- Configurable: default lead-time reminder schedule (default: 7 days, 24 hours, 1 hour before)
- Configurable: severity definitions and color codes
- Configurable: component catalog (the list of named components shown on status page)
- Configurable: maintenance-page copy template (delegates to `content-management` if installed)
- Configurable: public status page URL and branding (delegates to `brand-studio` if installed)
- Toggle: allow public subscription to status updates (default: on)
- Toggle: auto-publish incidents to public page immediately (default: off, require admin to confirm publish)
- Configurable: which roles can declare maintenance / open incidents
- Configurable: notification channels enabled (email, in-app, webhook, RSS)
- Configurable: read-only mode response message and HTTP status code (default: 503 Service Unavailable)

---

## Roles & permissions

- **Platform admin / on-call engineer:** full access, schedule, declare, end, edit status updates
- **Communications role (optional):** can edit status updates and copy but cannot toggle maintenance mode
- **Read-only viewer:** can see maintenance schedule and incident history but cannot modify
- **End user / subscriber:** subscribes to status updates, sees banners and status page
- **Allowlisted user (any role):** bypasses maintenance mode entirely during active windows

---

## Platform interactions

### Events emitted
- `maintenance.scheduled`, payload includes window ID, start, end, severity, mode, affected components.
- `maintenance.started`, fires when a window's start time arrives or admin manually enters maintenance.
- `maintenance.mode_changed`, fired when admin shifts mode mid-window (e.g., read-only → full lockdown).
- `maintenance.ended`, fires at scheduled end or on admin override.
- `maintenance.cancelled`, pre-start cancellation.
- `incident.opened`, payload includes incident ID, severity, components, first update.
- `incident.updated`, every status-update post.
- `incident.status_changed`, payload includes old and new lifecycle status.
- `incident.resolved`
- `maintenance.subscriber_added` / `maintenance.subscriber_removed`
- `maintenance.allowlist_changed`

### Events consumed
- `tenant.created` (from `tenant-management`), optional: auto-subscribe a tenant's admin to platform-wide status updates.
- `tenant.deleted`, purge tenant-scoped maintenance subscriptions per retention policy.
- External monitoring webhooks (uptime monitors, error trackers), open incidents automatically when configured.

### Hard dependencies
- A mailer for sending notifications.
- The ability to intercept end-user requests (middleware, API gateway, or equivalent) to enforce read-only / lockdown modes.

### Soft dependencies
- `audit-log`, for forensic trail of who declared maintenance, when, and why. Strongly recommended for any regulated environment.
- `tenant-management`, for per-tenant maintenance scoping in multi-tenant projects.
- `brand-studio`, for branding the public status page and notification emails.
- `content-management`, for richer maintenance-page copy and post-mortems.
- `marketing-campaigns`, can use the campaign infrastructure to deliver notifications at scale.
- `user-management`, for resolving subscriber identity and the allowlist.
- `engagement-analytics`, for status-page subscriber growth metrics.

### Shared entities
- Owns `maintenance_window`, `incident`, `incident_update`, `component`, `status_page_subscriber`, `maintenance_allowlist_entry`.

---

## Considerations & edge cases

### Other considerations

- **Read-only mode is the hard part.** Marking the platform read-only requires every mutating endpoint to check the maintenance state cheaply (cache it; don't query per request). Missed endpoints cause confusing partial failures. Plan an audit of mutating endpoints during integration.
- **Status page must stay up when the platform is down.** Hosting the status page on the same infrastructure as the platform defeats its purpose during a real outage. Document the deployment expectation: status page on independent infrastructure (separate hosting, CDN-cached static pages, or a hosted status service).
- **Notification fan-out.** During a major incident, thousands of subscribers may need notifications simultaneously. Throttle via the configured mailer / `marketing-campaigns` to protect sender reputation.
- **Allowlist abuse.** Allowlisted users bypass maintenance mode, every entry must be audit-logged and reviewed periodically.
- **Time-zone bugs in scheduling.** Always store UTC; render in the user's local TZ. Display both UTC and local in admin schedule view to prevent off-by-12-hour errors.
- **Banner dismissal across sessions.** Per-user dismissal state (cookie or stored per user), don't show the same dismissed banner on every page load.
- **Per-tenant maintenance complexity.** When a platform-wide window overlaps a tenant-specific window, define precedence clearly (typically: more severe wins). Document this.
- **Public status page SEO and privacy.** Public status pages can leak architectural details. Decide what to expose (e.g., "API" as a single component) vs. internal-only (e.g., named microservices).
- **Incident post-mortem retention.** Some industries require retention windows for post-mortems (e.g., financial regulation, healthcare). Configurable retention policy.
- **Subscribers' email vs. transactional.** Status notifications are transactional, not marketing, but the recipient must still be able to unsubscribe (CAN-SPAM grey area). Default to including a clear unsubscribe link in non-critical status emails; omit only from `critical` severity outage notices.
- **Recovery validation.** After a maintenance window ends, automatically run health checks before clearing the banner. If checks fail, hold the banner and surface to admin.
- **Internationalization.** Status-page copy and notification emails should be translatable. The component names + statuses are the universal data; the surrounding copy is locale-specific.
- **Accessibility.** Maintenance banners must meet WCAG AA contrast and be screen-reader announceable. The static maintenance page must be navigable without JavaScript.
- **Hosted alternatives.** Many teams use a hosted status-page service rather than building this module's public surface from scratch. The MODULE.md describes the full build; in practice, projects often build the scheduling + banner + read-only mode here and embed an external status-page service for the public surface. Either path is valid.

---

## Configuration variables

- **Transactional email provider**, for notification delivery; provider-agnostic, the consuming project picks
- **Request middleware integration point**, how the module intercepts traffic to enforce read-only / lockdown (application framework middleware, API gateway rule, or reverse-proxy configuration)
- **Status page hosting**, same platform (with risk of going down together) / separate infrastructure / an external hosted status-page service / custom static-page deployment
- **External monitoring webhooks**, incoming sources that can open incidents automatically (e.g., uptime monitors, error trackers)
- **Tenant resolution strategy**, how the module knows which tenant a maintenance window targets (relevant in multi-tenant projects)
- **Read-only response code and message**, what mutating endpoints return during read-only mode (default: HTTP 503 + JSON `{ "error": "maintenance_in_progress", "expected_end": "<iso8601>" }`)
- **Status page URL / custom domain**, where the public page is served
- **Component catalog seed**, initial list of named components

---

## Out of scope

- The application-level performance monitoring itself (APM, error tracking, uptime monitoring), those are separate concerns; this module CONSUMES their signals via webhooks.
- The incident-response runbook tooling (on-call rotations, paging, escalation), separate concern; integrate with a dedicated on-call tool.
- Chaos engineering / load testing, different category.
- Automated rollback or self-healing actions during incidents, out of scope; this module captures status, it doesn't take corrective action.
- SLA contract tracking and customer credits, separate concern (could be a future module if it recurs).
- Public roadmap or feature changelog, see `feature-requests` and `content-management`.
- Internal team chat or war-room collaboration, different category; the post-mortem field captures the outcome, not the live coordination.

---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, mode definitions, platform interactions, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which transactional email / sending provider does the project use or prefer?
2. Build a custom public status page in this project, or embed an external hosted status-page service? If embedded, the v1 scope shrinks significantly.
3. Which maintenance modes are required at v1, just full lockdown, or also read-only and degraded?
4. Per-tenant maintenance windows in scope at v1, or platform-wide only?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, the specific middleware mechanism for enforcing read-only mode, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the clarifying questions above cover the more open ones.
