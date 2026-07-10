---
slug: service-provider-directory
summary: "Curated catalog of external service providers (consultants, vendors, specialists) discoverable by tenants, with profiles, categories, optional ratings, and inquiry routing."
category: "Tenancy & Partners"
tags: [directory, marketplace, partners, vendors, providers, ratings]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Service Provider Directory

## Identity

- **Slug:** `service-provider-directory`
- **Category:** Tenancy & Partners
- **Tags:** directory, marketplace, partners, vendors, providers, ratings
- **One-line purpose:** Curated catalog of external service providers (consultants, vendors, specialists) discoverable by tenants, with profiles, categories, optional ratings, and inquiry routing.

---

## What this module provides

- Provider profile management
  - Name, logo, bio, website, contact methods
  - Specialties / service categories
  - Geographic coverage (locations served)
  - Certifications, licenses, credentials (with verification status)
  - Hourly / project / retainer pricing range (optional, configurable)
  - Languages spoken
  - Media (photos, case studies, demo videos)
  - Featured testimonials
- Directory views (tenant / public)
  - Browse by category (faceted)
  - Search by name, specialty, location
  - Filter by: certifications, languages, price range, availability, rating
  - Sort by: featured, rating, alphabetical, distance, recently-active
  - Provider detail page
- Inquiry routing
  - Inquiry form on each provider profile (subject, message, optional preferred contact method)
  - Inquiry delivery: email to provider, in-app notification, optional admin CC
  - Auto-acknowledgement to inquirer
  - Inquiry history (provider + tenant can see their own)
  - Anti-spam protections
- Ratings + reviews (optional, toggleable)
  - 1–5 star ratings per inquiry-completed engagement
  - Written review with character limit
  - Provider response to reviews
  - Verified-engagement-only badge (review only enabled after a recorded engagement)
  - Aggregate score with review count
  - Moderation queue
- Admin curation
  - Application workflow (providers apply; admins review)
  - Provider lifecycle: `applied → reviewing → approved → suspended → archived`
  - Manual featuring (pin to top of category, homepage spotlight)
  - Bulk actions: status change, tag, export, suspend
  - Verification of credentials (manual or via integration)
- Categories taxonomy
  - Hierarchical (e.g., Legal → Corporate Law → Contract Review)
  - Configurable per project
  - Category descriptions and SEO metadata
- Tenant favorites / shortlists
  - Tenants can favorite providers
  - Build shortlists for comparison
  - Share shortlists with team members (within tenant)
- Provider self-service
  - Provider portal to manage own profile
  - View inquiry queue + respond
  - View analytics on profile views, inquiry rate, conversion
  - Update availability status
- Conversion tracking
  - Inquiry → engagement → completion
  - Time-to-respond metrics
  - Provider performance scoring (for surfacing decisions)

---

## Public surface

- Directory browse + search (configurable: tenant-only or public)
- Provider detail pages (configurable: tenant-only or public)
- Inquiry submission form (typically authenticated; can support anonymous with rate limits)
- Ratings + reviews display
- Optional SEO-friendly category landing pages

---

## Admin surface

- Provider list with curation status
- Application review queue
- Detail view with verification panel
- Category taxonomy editor
- Moderation queue for ratings/reviews
- Featured / spotlight configuration

---

## Settings

- Configurable: directory visibility (tenant-only / authenticated-public / fully-public)
- Configurable: category taxonomy
- Toggle: ratings + reviews enabled (default: off; opt-in due to moderation overhead)
- Configurable: review eligibility (any tenant / verified engagement only)
- Toggle: provider self-application enabled (default: on if marketplace-style, off if curated-only)
- Configurable: required fields per provider category
- Configurable: inquiry delivery rules (email / in-app / both)
- Toggle: anti-spam captcha (default: on for public)
- Configurable: pricing display (show / hide / range-only)

---

## Roles & permissions

- **Provider:** manage own profile, respond to inquiries, view own analytics
- **Tenant member:** browse, inquire, favorite, leave reviews (if eligible)
- **Tenant admin:** all tenant actions + manage tenant-level favorites
- **Admin (platform):** curate providers, moderate reviews, settings
- **Public:** browse (if enabled), inquire (if enabled)

---

## Platform interactions

### Events emitted
- `provider.applied`, payload includes applicant info, category.
- `provider.approved`, published to the directory.
- `provider.suspended` / `provider.archived`
- `provider.profile_updated`
- `provider.featured`
- `inquiry.submitted`, payload includes provider ID, inquirer (tenant + user), subject.
- `inquiry.responded`
- `inquiry.completed`, engagement completed.
- `review.posted`
- `review.moderated`
- `provider.verified`, credential verification completed.

### Events consumed
- `tenant.created` (from `tenant-management`), no automatic action, but tenant attributes influence default directory filters.
- `user.deleted`, anonymize inquirer / reviewer references.
- `tenant.deleted`, preserve provider records (independent of tenants), purge tenant favorites and inquiries per retention policy.

### Hard dependencies
- A mailer for inquiry routing and notifications.

### Soft dependencies
- `tenant-management`, for tenant-scoped favorites and inquiry attribution.
- `user-management`, for inquirer / reviewer identity.
- `audit-log`, for moderation actions and credential verification trail.
- `brand-studio`, for branded directory pages.
- `content-management`, for category descriptions, provider case studies.
- `engagement-analytics`, for directory usage and conversion metrics.

### Shared entities
- Owns `provider`, `provider_category`, `inquiry`, `review`, `favorite`.

---

## Considerations & edge cases

### Other considerations

- **Marketplace dynamics:** if providers compete for inquiries, ranking algorithms become political. Document the ranking signals clearly and resist hidden weighting.
- **Verification authenticity:** "verified" badges are valuable only if verification is real. Document the verification process; consider third-party verification services for high-stakes categories (legal, medical).
- **Liability:** if the platform refers tenants to a provider who causes harm, what's the liability? Surface clear disclaimers ("we don't endorse, we list"). Legal review recommended.
- **Review manipulation:** providers will attempt to game ratings. Tactics include fake reviews from sock-puppet accounts, retaliatory reviews after disputes. Verified-engagement-only reviews are the single best defense.
- **Provider departures:** when a provider archives or churns, what happens to their reviews? Default: keep historical reviews visible but mark provider as "no longer active".
- **PII in inquiries:** inquiry messages may contain sensitive details (medical, legal, financial). Encrypt at rest; access logs are critical (handled via `audit-log`).
- **Geographic search edge cases:** providers serving "remote" or "national" vs. providers tied to physical locations, different data model handling.
- **Multi-category providers:** a provider in three categories needs to appear in three search results without duplicating their profile. Use linking, not duplication.
- **Featured-provider monetization:** if the platform monetizes by selling featured slots, document clearly to users that featured means paid (FTC guidance varies by jurisdiction).
- **Internationalization:** providers may operate in multiple languages; bios should be translatable, search should respect locale.
- **GDPR for providers:** providers are typically businesses but may be individuals (e.g., solo consultants). Treat them with GDPR-grade care; their data is theirs.
- **Anti-poaching:** if the platform allows tenants to find providers and then conduct business off-platform, that's normal, don't try to lock down. But if revenue depends on commission, design the engagement-tracking and review-system around that workflow.

---

## Configuration variables

- **Mailer provider**
- **Geocoding provider**, for location search
- **Brand assets**, pulled from `brand-studio`
- **Verification provider**, optional; for credential lookups
- **Storage backend**, for media uploads
- **Directory visibility level**

---

## Out of scope

- Booking / scheduling with providers, separate concern; integrate with provider's preferred scheduler.
- Payment processing for engagements, separate concern, see `subscribers` for payments to the platform, but provider payments are a different flow.
- Provider-side CRM (managing their own clients), out of scope; providers use their own tools.
- Background checks at scale, relies on external services; this module is the directory, not the verifier.
- Dispute resolution / mediation, separate workflow; this module logs inquiries, doesn't resolve conflicts.
- A full RFP / RFQ workflow, possible v2; v1 is single-inquiry-to-provider.
- Provider-to-provider networking / community features, different category.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Visibility model, tenant-only, authenticated-public, or fully-public?
2. Ratings + reviews enabled at v1, or pure admin-curated directory?
3. Is provider self-application enabled, or admin-curated only?
4. What geographic search precision is needed (country / state / city / lat-lng radius)?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
