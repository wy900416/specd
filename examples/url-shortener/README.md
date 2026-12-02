# Worked example: URL shortener

A small, complete specd mini-root. It shows the format a real spec takes: a
validated `system` spec, its validation record, and a plan bound to the spec's
canonical hash.

```text
examples/url-shortener/
├── specs/system/url-shortener.md   validated POC spec
└── plans/url-shortener.md          draft plan, spec_sha bound to the record
```

## Run the checker

From the repository root:

```bash
bash tools/check.sh check --root examples/url-shortener
# checked 1 spec(s): 0 block(s), 0 warning(s)
```

CI runs the same command on every push and pull request.

## Watch it catch an out-of-band edit

In real use the agent makes every edit. The mutation below simulates a hand edit
so you can see the detector: copy the example, change one requirement id, and run
the checker again.

```bash
tmp=$(mktemp -d)
cp -r examples/url-shortener "$tmp/"
sed -i 's/### REQ-URL-SHORTENER-001:/### REQ-SYS-001:/' \
  "$tmp/url-shortener/specs/system/url-shortener.md"
bash tools/check.sh check --root "$tmp/url-shortener"
```

The checker reports `req-prefix` and a hash mismatch: the validated content was
edited, so the recorded `validated_sha` no longer matches.

## What the record proves

The spec was validated in a separate context against `checklists/validate.md`;
the record names the checklist hash and binds the result to the canonical hash.
The authorization guess ("any team member may create a short link") is a fenced
high-risk fact under `### POC risks` and must be confirmed before production.

This example is a format walkthrough, not a production system. The POC code and
acceptance run are not included yet.
