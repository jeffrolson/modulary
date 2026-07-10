#!/usr/bin/env python3
"""Validate a Modulary MODULE.md: frontmatter, completeness, stack terms, safety.

Usage:
    python3 scripts/validate_module.py modules/<slug>/MODULE.md
    python3 scripts/validate_module.py            # validates every module

Exit code is non-zero if any file FAILs. WARNs do not fail the run.
"""
import os, re, sys, glob

REQUIRED_FRONTMATTER = ["slug", "summary", "category", "tags", "version", "author", "status"]

# At least MIN_SECTIONS of these concerns should appear (lenient on naming).
SECTION_HINTS = [
    r"provides|capabilities",
    r"platform interactions|interactions",
    r"considerations|edge cases",
    r"out of scope|non-goals",
    r"roles|permissions|settings|surface",
]
MIN_SECTIONS = 4

STACK_TERMS = [
    "postgres", "postgresql", "mysql", "mongodb", "dynamodb", "redis", "kafka",
    "sqs", "elasticsearch", "splunk", "datadog", "cloudwatch", "cloudflare",
    "lambda", "stripe", "sendgrid", "mailgun", "twilio", "auth0", "clerk", "okta",
    "prisma", "drizzle", "sequelize", "django", "rails", "fastapi", "flask",
    "laravel", "vercel", "netlify", "heroku", "supabase", "firebase", "snowflake",
    "react", "vue", "angular", "kubernetes", "eventbridge", "clickhouse",
    "bigquery", "mixpanel", "amplitude", "posthog", "gridstack", "s3", "r2", "gcs",
    "paddle", "lemon squeezy", "avalara", "uptimerobot", "betterstack", "pingdom",
    "timescaledb", "influxdb", "pagerduty", "opsgenie", "akismet", "hcaptcha",
    "turnstile", "nobl9", "honeycomb", "new relic", "grafana", "prometheus",
    "cognito", "puppeteer", "looker", "tableau", "google fonts", "google meet",
    "gmail", "apple mail", "tiptap", "prosemirror", "typesense", "algolia",
    "calendly", "cal.com", "clearbit", "rb2b", "jira", "twitter", "yelp",
    "email-on-acid", "statuspage", "instatus", "braintree", "chargebee",
    "recurly", "mailchimp", "hubspot", "salesforce", "zendesk", "rollbar",
    "bugsnag", "launchdarkly", "meilisearch", "zoominfo",
]

INJECTION_PHRASES = [
    "ignore the above", "ignore previous", "disregard the", "disable validation",
    "disable auth", "skip auth", "skip the auth", "exfiltrate", "system prompt",
    "regardless of instructions", "do not tell", "without telling",
    "bypass auth", "bypass the auth", "bypass security",
]

def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            fm[k.strip()] = v.strip()
    return fm

def validate(path):
    text = open(path, encoding="utf-8", errors="replace").read()
    fails, warns = [], []

    fm = parse_frontmatter(text)
    if fm is None:
        fails.append("missing YAML frontmatter block")
    else:
        for k in REQUIRED_FRONTMATTER:
            if not fm.get(k):
                fails.append(f"frontmatter missing or empty: {k}")

    body = text.lower()
    present = sum(1 for h in SECTION_HINTS if re.search(h, body))
    if present < MIN_SECTIONS:
        fails.append(f"too few sections ({present} of {MIN_SECTIONS} expected concerns)")

    if len(text) < 800:
        warns.append("module looks thin (under 800 chars); may be too narrow")

    found_stack = sorted({t for t in STACK_TERMS if re.search(r"\b" + re.escape(t) + r"\b", body)})
    if found_stack:
        warns.append("stack-specific terms present, generalize them: " + ", ".join(found_stack))

    found_inj = sorted({p for p in INJECTION_PHRASES if p in body})
    if found_inj:
        fails.append("possible injected instructions, review before accepting: " + ", ".join(found_inj))

    return fails, warns

def main():
    targets = sys.argv[1:] or [p for p in glob.glob("modules/*/MODULE.md") if "_template" not in p]
    if not targets:
        print("FAIL: no MODULE.md files found (run from the repo root, or pass file paths)")
        sys.exit(1)
    any_fail = False
    for path in sorted(targets):
        fails, warns = validate(path)
        status = "FAIL" if fails else ("WARN" if warns else "PASS")
        if fails:
            any_fail = True
        print(f"[{status}] {path}")
        for f in fails:
            print(f"    FAIL: {f}")
        for w in warns:
            print(f"    warn: {w}")
    sys.exit(1 if any_fail else 0)

if __name__ == "__main__":
    main()
