# SC-014 ACPM — Changelog

All notable changes to the Agent Capability and Profile Model are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

A **MAJOR** version increment means an incompatible schema change (field removed, type changed, enum value removed).
A **MINOR** version increment means a backwards-compatible addition (new optional field or enum value).
A **PATCH** version increment means clarifications, documentation fixes, or non-normative example changes.

---

## [Unreleased]

### Documentation
- `README.md`: lists the Zenodo DOI of the earlier version, 1.0.0, next to the current one. Zenodo archived this release as a new record, so its page does not link to the earlier version.

## [1.1.0] — 2026-12-15

Backward-compatible: every 1.0 profile is a valid 1.1 profile. All additions are optional.

### Added

- **`track_record[]` (SPECIFICATION §N).** Observed results of an agent: for one outcome contract and one period, the number of runs and how many an independent check verified, found not achieved, or could not confirm. The figures are copied from an outcome summary defined by SC-006 3.5, which the entry cites by URL and digest. `python tools/check_track_record.py` compares a profile with the summaries it cites.
- **`provenance.signatures[]` (§F).** Signatures in the format of SC-006 3.5: detached JSON Web Signatures over the canonical JSON of the profile, each naming its key and algorithm. Several parties can sign one profile. The SC-006 reference tooling signs and verifies profiles.
- **`subject.identifiers[]`.** Typed links to the subject's A2A Agent Card, MCP Server Card, WIMSE or SPIFFE identity, or DID.
- **`sla.basis`.** `committed` or `observed`, closing the gap noted in 1.0.
- **Compliance values shared with SC-006 (§E).** `pii_handling` gains `detect`, `anonymize` and `reject`; `data_residency[]` gains `global`. An agent's declared needs can now be compared with a profile's offer by a program.
- `tools/test_track_record.py`, run in CI.

### Changed

- `provenance.signature` is deprecated in favour of `signatures[]`. It is still accepted, and still counts for the Enterprise level.
- The Invoice Chaser example is a 1.1 profile with a track record, identifiers and a signature. The public key is in `examples/keys/`.

- SC-006 is now called ADEF, Agent Definition and Exchange Format (formerly AAIF). References and links updated.
- SPECIFICATION §J: MCP Server Cards are final and deliberately exclude tools and capabilities, so the earlier advice to map ACPM capabilities onto them is withdrawn. MCP capability discovery now refers to `server/discover`; the `initialize` handshake was removed in MCP 2026-07-28.
- SPECIFICATION §J: added draft-wolfe-faf-agent, and updated the status of HACP and draft-aevum-agentcard, both expired.

### Fixed

- Example identifiers that were not valid UUIDs.
- Links to A2A, SC-006 and SC-013, and the validation command in CONFORMANCE.
- The UUID reference is RFC 9562, which obsoletes RFC 4122. The MCP Server Cards link follows the repository's new name. The version in the SPECIFICATION header.

---

## [1.0.0] — 2026-06-16

Initial public draft.

### Added

- **Root** — `sc_standard` (const `"SC-014"`), `sc_version` (semver, default `"1.0.0"`), `profile_id` (uuid).
- **subject** — `subject_type` (agent/platform/tool/model), `name`, `vendor`, `version`, `homepage`, `sc_refs[]` (cross-references to SC-006/SC-013/other Schema Commons documents).
- **capabilities[]** — `id` (dot-namespaced), `support` (native/emulated/partial/none), `version_constraint`, `notes`.
- **tools[]** — `protocol` (function/mcp/http/openapi), `max_concurrent_calls`, `auth_methods[]` (bearer/api_key/oauth2/aws_sigv4/vault).
- **models[]** — `provider`, `model_id`, `context_window`, `max_output_tokens`, `modalities[]` (text/image/audio/video/tool_use).
- **memory[]** — `backend` (in_memory/redis/postgres/sqlite/pinecone/weaviate/qdrant/chroma/custom), `scopes[]` (user/session/task/long_term).
- **trust** — `level` (untrusted/sandboxed/verified/attested/enterprise), `attestation` (issuer/method/evidence_url/issued_at/expires_at), `sandbox` (isolation/network_egress).
- **cost_profile** — `pricing_model` (free/usage_based/subscription/tiered/custom), `currency`, `unit_cost` (per/amount), `free_tier` (included_units/period).
- **sla** — `uptime_pct`, `p50_latency_ms`, `p99_latency_ms`, `support_tier`, `incident_response.severity1_minutes`.
- **delegation_rules[]** — `direction` (outbound/inbound), `target` (profile_id/capability_id/trust_level_min), `condition` (Condition type, reused from SC-006 AAIF §V), `action` (allow/deny/require_approval).
- **compliance** — `data_residency[]` (EU/US/UK/APAC/custom), `certifications[]`, `pii_handling` (none/redact/encrypt/forbidden).
- **provenance** — `authored_by`, `created_at`, `updated_at`, `license`, `signature`.
- **Extension namespace** — `^x-` patternProperties and root `_comment`, copied from SC-006 AAIF §W.
- **Conformance levels** — Basic → Tooled → Trusted → Priced → Enterprise (SPECIFICATION §I).
- Three examples: `invoice-chaser-profile.json` (agent), `langgraph-platform-profile.json` (platform), `gpt4o-model-profile.json` (model).
- `context.jsonld`, `draft-schemacommons-acpm-00.xml` (IETF Internet-Draft).

### Known gaps (tracked for future MINOR releases)

- No conformance self-certification report schema or `/.well-known` publication convention yet (see CONFORMANCE.md).
- No community extension registry for capability ids (unlike SC-006's `registries/`).
- No field distinguishing "committed" vs. "observed" SLA figures.
- No reference validator/CLI beyond the shared `tools/validate.py` schema check.
