# SC-014 · ACPM — Agent Capability and Profile Model

[![Schema Commons Standard](assets/schema-commons-badge.svg)](https://github.com/Observalytics-SL) ![Status Proposed](https://img.shields.io/badge/status-proposed-orange) [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25232400.svg)](https://doi.org/10.5281/zenodo.25232400) [![Cite](https://img.shields.io/badge/cite-CITATION.cff-blue)](CITATION.cff) [![IETF I-D](https://img.shields.io/badge/IETF%20I--D-draft--schemacommons--acpm--01-9cf)](https://datatracker.ietf.org/doc/draft-schemacommons-acpm/) [![CI](https://github.com/Observalytics-SL/acpm/actions/workflows/validate.yml/badge.svg)](https://github.com/Observalytics-SL/acpm/actions/workflows/validate.yml)

> **A structured capability profile for AI agents, platforms, tools, and models.** [SC-006 ADEF](https://github.com/Observalytics-SL/adef) (formerly AAIF) defines how to *run* a portable agent. [SC-013 AREG](https://github.com/Observalytics-SL/areg) defines how to *discover* one in a registry. ACPM defines what it *offers* — a machine-readable document declaring capabilities, trust posture, cost structure, SLA, and delegation rules in a form registries and orchestrators can compare directly.

## The problem

Every agent, platform, tool, and model vendor describes its capabilities differently — in marketing pages, free-text docs, or ad hoc JSON. There is no canonical, comparable, machine-readable way to ask "does this support MCP tool calls?", "what's its trust level?", "what does it cost per run?", or "can I delegate to it?" Registries and orchestrators end up writing bespoke per-vendor parsers, and capability matching, trust gating, and cost/SLA comparison are done by hand or not at all.

## The solution

A single, vendor-neutral capability profile that any agent, platform, tool, or model can publish:

```json
{
  "sc_standard": "SC-014",
  "sc_version": "1.1.0",
  "profile_id": "...",
  "subject": { "subject_type": "agent", "name": "...", "vendor": "...", "sc_refs": [...] },
  "capabilities": [
    { "id": "tool.mcp", "support": "native" },
    { "id": "memory.vector", "support": "emulated" }
  ],
  "tools": [...],
  "models": [...],
  "memory": [...],
  "trust": { "level": "verified", "attestation": {...}, "sandbox": {...} },
  "cost_profile": { "pricing_model": "usage_based", "unit_cost": { "per": "run", "amount": 0.04 } },
  "sla": { "uptime_pct": 99.5, "support_tier": "standard" },
  "delegation_rules": [...],
  "compliance": { "data_residency": ["EU"], "pii_handling": "redact" },
  "provenance": { "authored_by": "...", "license": "CC-BY-4.0" }
}
```

Capability ids use the same dot-namespaced vocabulary as [SC-006 ADEF](https://github.com/Observalytics-SL/adef)'s `required_capabilities[]` (`tool.mcp`, `memory.vector`, `orchestration.parallel`, ...), so an ADEF agent's requirements and an ACPM profile's offerings can be matched directly. ACPM profiles are referenced from SC-013 AREG registry entries and SC-006 ADEF agents via `sc_refs[]`.

## New in 1.1

- **Track record.** A profile can state what an agent has actually achieved: runs in a period, and how many an independent check verified, found not achieved, or could not confirm. The figures come from an SC-006 outcome summary that the profile cites by digest, so they can be checked ([§N](SPECIFICATION.md)).
- **Signatures you can check.** `provenance.signatures[]` uses the same format as SC-006, with a key id, and the SC-006 tooling signs and verifies profiles ([§F](SPECIFICATION.md)).
- **Identity links.** `subject.identifiers[]` ties a profile to an A2A Agent Card, an MCP Server Card, or a workload identity.
- **Comparable needs and offers.** The compliance values match SC-006, and `sla.basis` says whether a figure is a promise or a measurement.

Every 1.0 profile is still valid.

## Status & honest expectations

ACPM is a **brand-new, proposed standard with zero implementations and zero adopters**. It has not been used in production anywhere. The schema and examples validate cleanly today, but nothing yet generates, consumes, or enforces an ACPM profile in a real system. If you adopt it early, you are shaping the spec, not following an established one — say so, and we'll credit you as a founding adopter in [ADOPTERS.md](ADOPTERS.md).

ACPM does not replace SC-006 (ADEF) or SC-013 AREG; it sits alongside them as the capability/trust/cost layer that both can reference.

## Citation, conformance, and extensibility

- **Cite it.** [`CITATION.cff`](CITATION.cff), or the Zenodo DOI [10.5281/zenodo.25232400](https://doi.org/10.5281/zenodo.25232400), which covers 1.1.0 and later and resolves to the latest version. Zenodo keeps the earlier version as a separate record: 1.0.0 is [10.5281/zenodo.20845320](https://doi.org/10.5281/zenodo.20845320).
- **Self-certify conformance.** Pick a level from the table below and check your profile against it; see [CONFORMANCE.md](CONFORMANCE.md). The self-certification report format is **planned, not yet shipped** — see CONFORMANCE.md for what exists today versus what's still on paper.
- **Report issues safely.** [SECURITY.md](SECURITY.md) defines the threat model (mostly: nothing here is cryptographically enforced) and disclosure process.
- **Extend without forking.** The `^x-` namespace and `_comment` root key (mirrored from SC-006) let tools attach metadata without breaking strict validation.

## Use cases

| Role | Benefit |
|------|---------|
| **Registries & marketplaces** (e.g. SC-013 AREG) | List agents/platforms/tools/models with comparable, structured capability and cost data instead of free-text claims |
| **Orchestrators** | Match an ADEF agent's `required_capabilities[]` against ACPM profiles before dispatch; gate by `trust.level` |
| **Procurement / FinOps** | Compare `cost_profile` and `sla` across vendors on a like-for-like basis |
| **Security & compliance teams** | Check `trust.attestation`, `compliance.data_residency`, and `compliance.pii_handling` before approving a subject for use |
| **Platform builders** | Publish one profile instead of restating capabilities in docs, sales decks, and support tickets |

## Files

| File | Description |
|------|-------------|
| [SPECIFICATION.md](SPECIFICATION.md) | Full specification: terminology (RFC 2119), object model, field dictionary, trust/cost/SLA/delegation model, conformance levels, mapping to prior art, references |
| [ABSTRACT.md](ABSTRACT.md) | Structured abstract for registry submission, IETF I-D, and citation |
| [CONFORMANCE.md](CONFORMANCE.md) | Conformance levels and the (planned) self-certification report format |
| [SECURITY.md](SECURITY.md) | Threat model and vulnerability disclosure policy |
| [CITATION.cff](CITATION.cff) | Citation metadata (GitHub "Cite this repository" + Zenodo DOI) |
| [CHANGELOG.md](CHANGELOG.md) | Version history |
| [ADOPTERS.md](ADOPTERS.md) | Self-service adopter registry |
| [schema/profile.schema.json](schema/profile.schema.json) | JSON Schema (draft 2020-12) — capability profile document (sc_version 1.1.0) |
| [context.jsonld](context.jsonld) | JSON-LD context mapping all ACPM terms to URIs (schema.org, Dublin Core, ACPM vocab) |
| [examples/invoice-chaser-profile.json](examples/invoice-chaser-profile.json) | Agent profile: the SC-006 "Invoice Chaser" agent, trust `verified`, usage-based cost, with a track record and a signature (public key in [examples/keys/](examples/keys/)) |
| [examples/langgraph-platform-profile.json](examples/langgraph-platform-profile.json) | Platform profile: a LangGraph-style runtime, broad capabilities, trust `attested` |
| [examples/gpt4o-model-profile.json](examples/gpt4o-model-profile.json) | Model profile: GPT-4o, text+image+tool_use, usage-based per-1k-token cost |
| [draft-schemacommons-acpm-01.xml](draft-schemacommons-acpm-01.xml) | IETF Internet-Draft (xml2rfc v3) |

## Validate

```bash
python tools/validate.py
python tools/test_track_record.py
python tools/check_track_record.py examples/invoice-chaser-profile.json tests/track-record/outcome-summary.json
```

## Quick start: comparing two profiles

```python
import json, jsonschema

schema = json.load(open("schema/profile.schema.json"))

agent_profile = json.load(open("examples/invoice-chaser-profile.json"))
platform_profile = json.load(open("examples/langgraph-platform-profile.json"))

jsonschema.validate(agent_profile, schema)
jsonschema.validate(platform_profile, schema)

# Capability matching: does the platform support everything the agent needs?
needed = {c["id"] for c in agent_profile.get("capabilities", []) if c["support"] != "none"}
offered = {c["id"] for c in platform_profile.get("capabilities", []) if c["support"] in ("native", "emulated")}
missing = needed - offered
print("unsupported:", missing or "none — compatible")

# Trust gating
trust_order = ["untrusted", "sandboxed", "verified", "attested", "enterprise"]
ok = trust_order.index(platform_profile["trust"]["level"]) >= trust_order.index("verified")
print("platform meets minimum trust:", ok)
```

## Conformance levels

| Level | Requirements |
|-------|-------------|
| **Basic** | Valid schema; `subject` present |
| **Tooled** | Basic + `capabilities[]` non-empty |
| **Trusted** | Tooled + `trust.level` ∈ {verified, attested, enterprise} |
| **Priced** | Trusted + `cost_profile` present |
| **Enterprise** | Priced + `sla` + `compliance` + a signature (`provenance.signatures[]`) present |

See [SPECIFICATION.md §I](SPECIFICATION.md) for the full normative definitions.

## Companion standards

| Standard | What it adds |
|----------|-------------|
| [ADEF — SC-006](https://github.com/Observalytics-SL/adef) | Agent definition: how to *describe and run* a portable agent |
| [AREG — SC-013](https://github.com/Observalytics-SL/areg) | Agent registry: how to *publish and discover* agents |

*Licensed CC BY 4.0 — part of [Schema Commons](https://github.com/Observalytics-SL).*
