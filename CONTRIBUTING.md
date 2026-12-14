# Contributing to ACPM

*Published by [Observalytics SL](https://github.com/Observalytics-SL) — Schema Commons initiative.*

Thank you for your interest in the Agent Capability and Profile Model. Contributions of all sizes are welcome — typo fixes, new examples, capability namespace proposals, or implementation reports.

## Ways to contribute

- **Fix or clarify** the spec, schema descriptions, or examples.
- **Propose a capability namespace** — e.g. `tool.mcp`, `memory.redis`, `eval.faithfulness`.
- **Propose a new field** or enum value (backwards-compatible additions welcomed).
- **Report a validation issue** — if a valid real-world capability profile fails the schema, that is a bug.
- **Map a real platform or tool** to ACPM and document the gap.
- **Register as an adopter** — add yourself to [ADOPTERS.md](ADOPTERS.md) via PR.

## Repo layout

```
schema/
  profile.schema.json     # JSON Schema 2020-12 — the source of truth
examples/                 # at least two valid profile instances
context.jsonld            # JSON-LD context
SPECIFICATION.md          # full normative specification
CONFORMANCE.md            # conformance levels (Basic → Tooled → Trusted → Priced → Enterprise)
draft-schemacommons-acpm-01.xml   # IETF Internet-Draft source
tools/validate.py         # validation helper
```

## Local setup

```bash
python -m pip install jsonschema referencing
python tools/validate.py
```

## Quality bar

1. **Schema validates** — run `python tools/validate.py` before opening a PR.
2. **Examples are realistic** — use plausible agent or platform names and values.
3. **Fields are documented** — every added property needs a `description` in the schema.
4. **No breaking changes** without a major version bump — removing or retyping a required field is a breaking change.
5. **CHANGELOG updated** — add your change to the `[Unreleased]` section of [CHANGELOG.md](CHANGELOG.md).

## Capability namespaces

Capability identifiers use dot-namespaced strings: `<category>.<subcategory>`. Existing categories include `tool`, `memory`, `eval`, `orchestration`, `compliance`, and `cost`. New top-level namespaces require a proposal issue before being added; subcategories within an existing namespace can be added via PR.

## IETF Internet-Draft

The IETF draft (`draft-schemacommons-acpm-01.xml`) is maintained by the Schema Commons Steering Council. If your schema change is significant enough to warrant an IETF revision, note it in your PR and it will be queued for the next draft revision. You do not need to edit the XML directly.

## Commit & PR style

- One logical change per PR.
- Title format: `acpm: <short description>` — e.g. `acpm: add latency_p99_ms to sla object`.
- Reference the relevant section of SPECIFICATION.md if applicable.
- Keep design rationale in the PR description; the spec text stays normative and concise.

## Licence

By contributing you agree your contribution is licensed under **CC BY 4.0** (documentation and schemas) or **Apache 2.0** (tooling), matching the existing licence.
