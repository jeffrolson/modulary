---
slug: subscribers
summary: "Unified subscriber management spanning email/newsletter, paying customers, and blended modes, with the smarts to handle whichever shape the platform actually has."
category: "Customer Lifecycle"
tags: [subscribers, subscriptions, billing, email-list, paying-customers, churn]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Subscribers

## Identity

- **Slug:** `subscribers`
- **Category:** Customer Lifecycle
- **Tags:** subscribers, subscriptions, billing, email-list, paying-customers, churn
- **One-line purpose:** Unified subscriber management spanning email/newsletter, paying customers, and blended modes, with the smarts to handle whichever shape the platform actually has.

---

## Modes

This module supports three configuration modes. A project picks one at integration time.

- **Email mode**, Subscribers are people on a list. No billing, no plan. Used for newsletters, marketing opt-ins, content notifications.
- **Paying mode**, Subscribers are paying customers with a recurring plan. Billing cycles, invoices, dunning, plan changes.
- **Blended mode**, Every paying customer is also on the email list; non-paying email subscribers exist alongside paying ones, both viewable in the same admin surface with mode-specific columns and filters.

The mode is a setting (see Settings). Features in the list below are tagged `[email]`, `[paying]`, or `[both]` to indicate when they apply.

---

## What this module provides

### Public surface

- `[both]` Subscribe form (configurable: inline widget, modal trigger, footer signup, dedicated landing page)
- `[paying]` Pricing page rendering (pulls from configured plans)
- `[paying]` Checkout flow (delegates to the configured billing provider)
- `[both]` Manage-subscription portal for end users (update plan, update payment, cancel, manage email preferences)
- `[both]` One-click unsubscribe link in every outbound email (compliance, CAN-SPAM, GDPR)

### Admin list view

- `[both]` Paginated list of subscribers
  - Sort by: signup date, last activity, status, plan (paying mode), MRR contribution (paying mode), engagement score (email mode)
  - Filter by: status (active / paused / churned / trialing / past-due / unsubscribed), plan, signup source, signup-date window, last-activity window, tags, email-bounce state
  - Search by: name, email, internal ID, billing-provider customer ID
  - Saved views (e.g., "at-risk paying customers", "unengaged email subscribers > 90 days")
- `[both]` Bulk actions: export, tag/untag, opt-out, segment, bulk email handoff to `marketing-campaigns`

### Subscriber detail view

- `[both]` Profile snapshot (linked to `user-management` if the subscriber is also a user)
- `[email]` Engagement history (sends, opens, clicks, bounces, complaints)
- `[paying]` Billing history (invoices, payments, refunds, failed charges, plan changes, proration events)
- `[paying]` Current subscription state (plan, MRR contribution, next bill date, payment method on file, trial state)
- `[both]` Lifecycle event timeline (signup, plan changes, status transitions, manual notes)
- `[both]` Custom tags
- `[both]` Internal admin notes (not visible to subscriber)

### Actions on a subscriber

- `[both]` Pause / resume (temporary stop without churn)
- `[both]` Tag / untag
- `[both]` Add internal note
- `[email]` Mark as opted out (with reason)
- `[email]` Resubscribe (admin override, audit-logged)
- `[paying]` Change plan (with proration preview)
- `[paying]` Apply discount / coupon
- `[paying]` Issue refund (with confirmation, partial or full)
- `[paying]` Cancel subscription (immediate or end-of-period)
- `[paying]` Force-update payment method (sends self-service link)
- `[paying]` Override billing date (one-time skip, with reason)
- `[paying]` Mark as VIP (exempts from automated dunning)

### Lifecycle workflows

- `[email]` `prospect → active → unsubscribed → resubscribed`
- `[paying]` `trialing → active → past-due → churned → reactivated`
- `[both]` Configurable grace period between `past-due` and `churned`
- `[paying]` Dunning sequence (configurable: retry schedule, max attempts, fallback action)

### Plans (paying mode)

- `[paying]` Define plans (name, price, billing interval, included features as free-form tags)
- `[paying]` Define add-ons / metered units
- `[paying]` Configure trial periods (duration, requires payment method y/n)
- `[paying]` Configure proration behavior
- `[paying]` Schedule plan-price changes with grandfathering rules

### Reports

- `[paying]` MRR / ARR / churn-rate / LTV dashboards
- `[email]` List growth / churn / engagement-rate dashboards
- `[both]` Cohort retention view

---

## Public surface

See "Public surface" sub-section above. Summary:
- Subscribe form: position configurable (footer, inline, modal, dedicated page)
- End-user portal: self-service manage / cancel / update preferences
- Outbound emails: every one carries a compliance unsubscribe link

---

## Admin surface

See "Admin list view" and "Subscriber detail view" above. Empty state shows "No subscribers yet, embed your subscribe form" with copy-pasteable embed snippet. Loading state uses skeleton rows. Error states surface specific failures (e.g., "Refund failed at provider: reason").

---

## Settings

- **Mode**, `email | paying | blended` (default: project-specified at install)
- Toggle: allow self-service cancellation (paying mode)
- Toggle: require email confirmation before active subscriber state (default: on, compliance)
- Toggle: send welcome email on subscribe (default: on)
- Configurable: dunning sequence (paying mode), array of retry intervals in hours
- Configurable: grace period from `past-due` to `churned` (default: 7 days)
- Configurable: trial length (paying mode, per plan)
- Configurable: subscribe form copy and styling (delegates to `brand-studio` if installed)
- Configurable: unsubscribe page copy
- Configurable: email-engagement scoring weights (opens / clicks / replies)

---

## Roles & permissions

- **End user (the subscriber):** manage their own subscription via the self-service portal
- **Admin:** full read/write on subscribers within their tenant scope, including refunds and plan changes
- **Billing-restricted role** (optional): can view subscribers but cannot issue refunds or change plans
- **Marketing-restricted role** (optional): can manage email-mode subscribers and tags but cannot see billing fields

---

## Platform interactions

### Events emitted
- `subscriber.created`, fired on any new subscriber (email or paying).
- `subscriber.activated`, fired when a `prospect` becomes `active`.
- `subscriber.unsubscribed`, email mode.
- `subscriber.resubscribed`, email mode.
- `subscription.trial_started`, paying mode.
- `subscription.trial_ending_soon`, fires N days before trial end (configurable).
- `subscription.activated`, paying mode, first successful charge after trial or on direct paid signup.
- `subscription.payment_succeeded`, every successful recurring charge.
- `subscription.payment_failed`, initial fail, before dunning.
- `subscription.past_due`, entered past-due state.
- `subscription.cancelled`, admin or self-initiated.
- `subscription.churned`, automatic on dunning exhaustion.
- `subscription.reactivated`, churned subscriber returns.
- `subscription.plan_changed`, payload includes old plan, new plan, proration amount.
- `subscription.refund_issued`

### Events consumed
- `user.deleted` (from `user-management`), cancels active subscriptions for the deleted user, anonymizes email-mode records per retention policy.
- `user.created` (from `user-management`), if subscriber records exist for the new user's email, links them.
- `tenant.deleted` (from `tenant-management`), cancels and exports all subscribers belonging to the tenant.

### Hard dependencies
- For email mode: an outbound email mechanism (transactional mailer or `marketing-campaigns`).
- For paying mode: a billing provider integration (a payment provider, a merchant of record, or custom). This module is provider-agnostic, it describes the interface, not the integration.

### Soft dependencies
- `user-management`, strongly recommended; without it, subscribers are detached records not linked to user accounts. Blended mode effectively requires it.
- `audit-log`, without it, financial actions (refunds, plan changes) are not forensically traceable.
- `marketing-campaigns`, for sending list emails. Without it, only transactional emails work.
- `engagement-analytics`, for cohort and retention analysis. Without it, the reports section is limited to raw counts.
- `brand-studio`, for styling the subscribe form and end-user portal.

### Shared entities
- Owns the `subscriber` and `subscription` entities.
- References `user` (owned by `user-management`) by ID.
- References `tenant` (owned by `tenant-management`) by ID for tenant scoping.

---

## Considerations & edge cases

### Other considerations

- **Multi-tenant billing:** if the platform is multi-tenant and bills tenants (not individual users), the "subscriber" is a tenant. The MODULE supports both shapes via the `subject_type` configuration variable.
- **Tax handling (paying mode):** the integrating project decides whether the billing provider's built-in tax service handles tax, or whether to surface tax-ID collection in this module. Both paths described.
- **Failed-payment retry strategy:** configurable per project. Default: 3 retries at days 1, 4, 7, then `churned`. The MODULE describes the configuration shape, not a fixed schedule.
- **Refund vs. credit:** some integrations prefer issuing account credit over refunding to the payment method. The MODULE supports both flows, controlled by setting.
- **Email bounces and complaints:** auto-suppress addresses with hard bounces or spam complaints (compliance, sending to a known-bad address can poison sender reputation).
- **GDPR data export:** subscriber export must include billing history (paying mode) and engagement history (email mode).
- **Webhook idempotency from billing provider:** the billing provider will re-fire webhooks on retry; the integration layer must deduplicate by event ID before this module updates state.
- **Currency:** plans may have multiple currencies. The MODULE supports per-plan currency, not per-subscriber dynamic currency conversion.
- **Proration math:** never computed in this module; always delegated to the billing provider, then the result is recorded.
- **Compliance unsubscribe latency:** unsubscribe must take effect within 10 business days (CAN-SPAM), in practice, immediately for this module's UI, but mailer queues must respect the flag.
- **VIP exemption from dunning:** flagged accounts skip automated dunning and route to admin attention instead, useful for enterprise relationships.
- **Coupon abuse:** rate-limit coupon application; track redemption counts; expire by date and by usage cap.

---

## Configuration variables

- **Mode**, `email | paying | blended` (the dominant configuration choice)
- **Subject type**, `user | tenant` (who is the thing being subscribed: individual user or organization?)
- **Billing provider**, paying mode (a payment provider, a merchant of record, or custom)
- **Mailer provider**, for transactional subscriber emails
- **Default currency**, paying mode
- **Tax handling**, `provider | self`
- **Welcome-email template**, references `content-management` or inline
- **Subscribe form embed style**, inline / modal / footer / dedicated page

---

## Out of scope

- The billing provider integration itself, this module describes the contract, not the integration code.
- Email delivery, handled by `marketing-campaigns` (for broadcasts) or a transactional mailer (for one-off subscriber emails).
- Authentication and login, handled by the auth provider and `user-management`.
- The actual content of marketing emails, composed in `marketing-campaigns`.
- Public-facing pricing-page design, `brand-studio` handles styling; this module exposes plan data for rendering.
- Affiliate / referral programs, separate concern, separate future module.
- Usage-based metered billing math (computing how much to bill based on usage events), out of scope; this module accepts the billing provider's computed amount.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which mode does this project need at v1, email, paying, or blended?
2. If paying mode: which payment processor or merchant of record?
3. Is the subscriber subject a user or a tenant (i.e., does the platform bill individuals or organizations)?
4. What currencies and tax-handling approach (provider-handled like the payment processor's built-in tax service, or self-managed)?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
