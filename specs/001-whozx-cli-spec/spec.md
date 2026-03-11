# Feature Specification: Initial whozx CLI Specification

## Context

- Problem statement: Users need a fast, dependable way to inspect a domain's DNS and
  registration status from the command line without manual lookups across multiple tools.
- User persona: Domain owners, operations engineers, and security analysts who need
  immediate domain intelligence during troubleshooting and routine checks.
- Success criteria: The CLI delivers useful domain reports by default, remains useful
  during partial upstream failures, and makes missing information explicit.

## Clarifications

### Session 2026-03-11

- Q: How should execution outcomes be signaled to callers? → A: Always return `0` and express execution status only in output content.
- Q: Which structured output format should the initial release support? → A: JSON only.
- Q: Which upstream source should provide registration data in the initial release? → A: RDAP only.
- Q: In JSON mode, how should validation failures be returned? → A: Use the same top-level report shape with explicit outcome and error fields.
- Q: Which DNS record types should the initial release include in DNS findings? → A: A, AAAA, NS, MX, and TXT.

## User Scenarios & Testing

### Primary User Story

A user runs a single command with a domain and immediately receives a report that is useful
for operational decisions.

### Acceptance Scenarios

1. Given a valid domain argument, when the user runs the default command, then the tool
   returns a readable report with domain metadata, DNS findings for A, AAAA, NS, MX, and
   TXT records, and registration findings.
2. Given both command argument and piped input, when both are present, then the command
   argument is used and reported as the effective query target.
3. Given a subdomain input, when processed, then the report targets the registrable domain
   and clearly shows the evaluated domain.
4. Given one unavailable upstream source and at least one available source, when queried,
   then the tool returns partial results and marks unavailable sections explicitly.
5. Given an invalid domain input, when queried, then the tool returns a clear validation
   error with an explicit non-success outcome in the response content.

### Edge Cases

- Internationalized or unusual but valid domain formats.
- Network timeouts for one source while another source remains reachable.
- Missing records from otherwise successful source responses.

## User Experience

### Default Path (Mandatory)

The default interaction requires only a domain input and no prior configuration. Users
receive an immediately readable report that highlights what is known, what is missing, and
whether results are partial.

### Optional Advanced Behavior

Advanced behaviors that add user cognitive load are available but optional, including
structured output mode, retry tuning, and alternative input channel usage.

## Functional Requirements

1. The system MUST accept a domain query from command argument or standard input, with
   command argument taking precedence when both are provided.
2. The system MUST normalize subdomain input into its registrable domain target before
   querying upstream sources.
3. The system MUST collect domain intelligence from at least two independent source types:
   name-resolution data and registration data, with registration data sourced from RDAP
   in the initial release.
4. The system MUST provide a readable default report format with clearly labeled sections.
5. The system MUST provide a JSON structured output mode suitable for downstream
   automation.
6. The system MUST include A, AAAA, NS, MX, and TXT record lookups in DNS findings for
   the initial release.
7. The system MUST continue execution and return partial results when at least one source
   succeeds.
8. The system MUST explicitly mark missing or unavailable values and MUST NOT fabricate
   values from assumptions.
9. The system MUST provide deterministic process exit codes: `0` when at least one source
   succeeds and `1` only when all upstream sources fail.
10. The system MUST return actionable validation feedback for malformed domain input.
11. The system MUST expose advanced behaviors as opt-in options, not default behavior.
12. The system MUST return validation failures in JSON mode with clear, actionable error
    output suitable for CLI consumers.

## Non-Functional Requirements

- Maintainability constraints (simplicity, dependency choices, ownership): The feature
  scope MUST favor stable, easily understandable behavior over novelty, with clear
  responsibility for future maintenance.
- Performance constraints: Under normal network conditions, most valid domain queries
  should complete in a few seconds.
- Reliability constraints: Partial upstream failure MUST not block delivery of available
  data.
- Style and quality constraints (PEP 8, lint, tests): Project artifacts MUST remain
  consistent with repository quality and style standards.

## Data Contract

- Output schema changes: Establish an initial stable report contract for default readable
  output and JSON structured output.
- Backward compatibility notes: Future changes MUST preserve core fields or provide clear
  migration guidance.
- Missing-data markers: Unavailable values MUST be represented explicitly and consistently
  across output modes.
- Outcome signaling: Executions MUST return process exit code `0` when at least one
  upstream source succeeds and `1` only when all upstream sources fail.
- Structured format scope: Initial structured output support is limited to JSON.
- Registration source scope: Initial registration lookups use RDAP only.
- Validation failure shape: Validation failures return clear error output and a non-zero
  process exit code.
- DNS scope: Initial DNS findings include A, AAAA, NS, MX, and TXT records.

## Key Entities

- Domain Query: User-supplied domain input and its normalized registrable form.
- Source Result: A source-specific payload with status (`available` or `unavailable`),
  source kind (`dns` or `rdap`), and returned data fields.
- Consolidated Report: Combined output that includes domain metadata, per-source sections,
  and explicit missing-data markers when lookups return no values.

## Assumptions

- The CLI is used in environments with intermittent network variability.
- Users value immediate operational insight over exhaustive historical analysis.
- Initial scope is single-domain query per invocation.

## Acceptance Criteria

1. At least 95% of valid domain queries complete with a user-readable result in under
   5 seconds under normal network conditions.
2. In first-run usability checks, at least 90% of users complete a successful default
   query without custom configuration.
3. In 100% of partial-failure test scenarios, available source data is still returned and
   unavailable sections are explicitly identified.
4. In 100% of invalid-input scenarios, users receive a clear validation message and a
   non-success outcome in response content.
5. In 100% of sampled structured outputs, missing values are explicit and never implied
   by silent defaults.
