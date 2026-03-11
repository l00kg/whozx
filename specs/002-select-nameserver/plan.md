# Implementation Plan: User-Selected DNS Server

**Branch**: `002-select-nameserver` | **Date**: 2026-03-11 | **Spec**: [spec.md](/whozx/specs/002-select-nameserver/spec.md)
**Input**: Feature specification from `/specs/002-select-nameserver/spec.md`

## Summary

Add an opt-in `-r` CLI option that lets a user direct DNS lookups through a specific resolver in the format `[ip/hostname][:port]` while keeping the current default path unchanged. The implementation extends CLI parsing, query input modeling, DNS client configuration, and text/JSON output so the effective resolver is explicit and partial-failure behavior is preserved when the selected resolver is unreachable.

## Technical Context

**Language/Version**: Python 3.14  
**Primary Dependencies**: Typer, Rich, Pydantic v2, dnspython, tld  
**Storage**: N/A  
**Testing**: pytest, jsonschema, ruff check .  
**Target Platform**: Local CLI execution on Python-supported environments
**Project Type**: CLI application  
**Performance Goals**: 95% of queries with a reachable selected resolver complete within 5 seconds under normal network conditions  
**Constraints**: Preserve zero-config default behavior; preserve argument-over-stdin precedence; preserve registrable-domain extraction; preserve exit codes (`0` if any primary source succeeds, `1` otherwise); keep missing data explicit in text and JSON output  
**Scale/Scope**: Single-domain query per invocation, one optional resolver override per invocation, existing seven DNS record types, text and JSON outputs

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- `PEP 8 First-Class Code Style`: Pass. Work remains within existing Python modules and must keep `ruff check .` and `pytest` green.
- `Maintainability Over Short-Term Novelty`: Pass. Resolver override is implemented by extending existing CLI and DNS client seams instead of introducing new abstractions or dependencies.
- `Zero-Config Valuable Default`: Pass. `-r` is optional and default behavior remains unchanged when omitted.
- `Partial-Failure Resilience`: Pass. Design keeps RDAP independent from resolver selection and preserves partial results when DNS fails.
- `Cognitive Load Must Be Opt-In`: Pass. Resolver selection is a single optional flag and does not alter baseline usage.
- `Missing Data Must Be Explicit`: Pass. Output design adds explicit resolver metadata and retains per-record DNS errors without fallback masking.

Post-Design Re-check:

- Pass. Phase 1 artifacts keep the resolver override scoped to DNS only, make the effective resolver visible in both text and JSON output, and preserve current failure and exit-code semantics.

## Project Structure

### Documentation (this feature)

```text
specs/002-select-nameserver/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/
│   └── query-command.yaml
└── tasks.md             # Phase 2 output (/speckit.tasks command - NOT created by /speckit.plan)
```

### Source Code (repository root)
```text
src/
└── whozx/
    ├── cli.py
    ├── config.py
    ├── dns_client.py
    ├── formatters.py
    ├── input_parser.py
    ├── models.py
    ├── report.py
    └── errors.py

tests/
├── conftest.py
├── contract/
│   └── test_domain_report_json_contract.py
├── integration/
│   ├── test_cli_json_output.py
│   ├── test_cli_text_report.py
│   ├── test_partial_failure_exit_codes.py
│   └── test_retry_flags.py
└── unit/
```

**Structure Decision**: Use the existing single-project CLI layout. The implementation is concentrated in `src/whozx/` with regression coverage across unit, integration, and contract tests under `tests/`.

## Complexity Tracking

No constitution violations or special complexity exemptions are expected for this feature.
