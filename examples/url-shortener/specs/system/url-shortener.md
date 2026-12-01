---
id: url-shortener
kind: system
title: "URL Shortener"
summary: "Short links for a small internal team."
status: validated
stage: poc
owner: "internal-tools"
updated: 2026-12-02
tags: [poc]
validated_sha: "0afe74050ff329223f5a6f391e4b845f1a7a4358ec689dfc22dd2423e43d1969"
links: []
---

# URL Shortener

> Draft hypothesis. The spec-author captures what the user said, then infers and
> labels the rest; only the validator sets `validated`. POC specs carry no version.

## Source

> Build a small URL shortener for our internal team: paste a long link, get a
> short code, and open the short link to reach the original page. 2026-12-02

## Context

The internal team shares long links in chat and docs. A short code is easier to
paste and read. The POC covers one team and one deployment.

- **Actors:** a team member creates a short link; anyone with the link opens it.
- **Non-goals:** custom domains, analytics, public signup, link editing, link
  expiry.

## Acceptance

| Goal | Signal | Scenario | Expected result | Maps to |
|---|---|---|---|---|
| `GOAL-001` | a teammate can turn a long link into a short one | A teammate pastes a valid URL and shortens it. | The result contains a short code. | `REQ-URL-SHORTENER-001` |
| `GOAL-002` | a short link opens the original page | A teammate opens a short link in a browser. | The original page opens. | `REQ-URL-SHORTENER-002` |

## Requirements

### REQ-URL-SHORTENER-001: Create a short code

- **Priority:** must
- **Source:** user
- **Given:** an absolute `http` or `https` URL
- **When:** the team member shortens it
- **Then:** the response contains a short code

### REQ-URL-SHORTENER-002: Resolve a short code

- **Priority:** must
- **Source:** user
- **Given:** an existing short code
- **When:** someone opens it
- **Then:** the browser reaches the original URL

## Assumptions

| # | Assumption | Basis | Risk | Confirmed | Revisit |
|---|---|---|---|---|---|
| 1 | Links live in memory and are lost on restart | POC simplification in SPEC §7: in-memory store | low | no | before production |
| 2 | Only `http` and `https` URLs are accepted | The source says "link"; these are the common cases | low | no | first user feedback |
| 3 | Any team member may create a short link | The source names an internal team, not roles | high | agent (POC) | before production |

## Agent Decisions

| # | Question | Chosen | Why | Alternatives | Reversible | Revisit after |
|---|---|---|---|---|---|---|
| 1 | How to generate a short code | random base62, six characters | simple and enough space for the POC | hash of the URL | yes | 10k links |
| 2 | What to do with a duplicate URL | create a new code every time | keeps the create path stateless | reuse the existing code | yes | first user feedback |

## Conflicts

| # | Other spec | Conflict | Options | Resolution |
|---|---|---|---|---|
| | | | | |

<!-- BEGIN VALIDATION -->
## Validation

- At: 2026-12-02T07:22:27+08:00
- Result: pass
- Checklist: checklists/validate.md @ a414c3e470ac
- Checks: §1 pass, §2 pass, §3 pass, §4 pass, §5 pass, §6 pass, §7 pass, §8 pass, §9 pass, §10 pass (1 warning), §11 n/a

### POC risks

- `examples/url-shortener/specs/system/url-shortener.md:65` — authorization inferred: any team member may create a short link; fenced as `Risk: high` / `Confirmed: agent (POC)` / `Revisit: before production`; confirm before production
<!-- END VALIDATION -->
