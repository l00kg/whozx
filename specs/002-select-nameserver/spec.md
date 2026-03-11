# Feature Specification: User-Selected DNS Server

**Feature Branch**: `002-select-nameserver`  
**Created**: 2026-03-11  
**Status**: Draft  
**Input**: User description: "在whozx这个应用创建一个新功能， 在查询的时候可以指定通过哪个dns服务器进行查询"

## Clarifications

### Session 2026-03-11

- Q: What DNS server input formats should the feature accept? → A: IP address, hostname, and optional port.
- Q: What should happen if the specified DNS server fails during lookup? → A: Return RDAP results when available and report DNS lookup failures explicitly, with no automatic fallback.
- Q: How should users provide the DNS server override on the CLI? → A: Use `-r` with the format `[ip/hostname][:port]`, for example `whozx -r 8.8.8.8 xxx.com` or `whozx -r google.dns xxx.com`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Query Through A Specific DNS Server (Priority: P1)

An operator can run a domain query and direct the DNS lookups through a specific DNS server for that single invocation.

**Why this priority**: This is the core user value. Without server selection, users cannot compare results from different resolvers or troubleshoot resolver-specific behavior.

**Independent Test**: Can be fully tested by running a query with a user-specified DNS server and confirming the DNS results are produced from that server while the rest of the command still completes.

**Acceptance Scenarios**:

1. **Given** a user provides a valid domain and a reachable DNS server, **When** the query runs, **Then** DNS lookups use the specified server for that invocation and the report returns the resulting DNS data.
2. **Given** a user provides a valid domain and a specified DNS server, **When** the query completes, **Then** the output makes it clear which DNS server was used.
3. **Given** a user provides a DNS server as an IP address, hostname, or value with an explicit port, **When** the query runs, **Then** the system accepts the value and uses that exact DNS server target for DNS lookups.
4. **Given** a user provides `-r [ip/hostname][:port]` on the command line, **When** the query runs, **Then** the system interprets that value as the DNS server override for that invocation.

---

### User Story 2 - Keep Default Behavior When No Server Is Specified (Priority: P2)

A user who does not need resolver control can continue running the command without changing their existing workflow.

**Why this priority**: The new feature must not break the current default path or force extra input for common use.

**Independent Test**: Can be fully tested by running the command without a DNS server override and confirming behavior matches the current default lookup flow.

**Acceptance Scenarios**:

1. **Given** a user runs a query without specifying a DNS server, **When** the query completes, **Then** the system uses its default DNS lookup behavior and returns output in the existing format.

---

### User Story 3 - Receive Clear Feedback For Invalid Or Unreachable Servers (Priority: P3)

A user gets explicit feedback when the selected DNS server cannot be used, instead of receiving ambiguous missing-record output or an unnoticed fallback.

**Why this priority**: Resolver troubleshooting depends on trusting that the selected server was actually used and that failures are visible.

**Independent Test**: Can be fully tested by running queries with malformed or unreachable DNS server values and confirming the user sees explicit failure information with no silent fallback.

**Acceptance Scenarios**:

1. **Given** a user provides a malformed DNS server value, **When** the query starts, **Then** the system rejects the request with actionable validation feedback.
2. **Given** a user provides an unreachable DNS server, **When** the query runs, **Then** the system reports the lookup failure clearly and does not switch to a different DNS server automatically.
3. **Given** a user provides a specified DNS server that fails during lookup, **When** non-DNS query sources still succeed, **Then** the system returns the available non-DNS results and explicitly marks the DNS lookup failures.

### Edge Cases

- A specified DNS server responds for some record types but times out or fails for others.
- The specified DNS server returns a different answer set from the system default resolver.
- A user supplies a DNS server value that is syntactically valid but cannot be reached.
- A user supplies a DNS server hostname or a DNS server value with an explicit port.
- A user supplies `-r` with a hostname or IP and omits the port.
- A user supplies a subdomain query together with a DNS server override.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST allow a user to specify a DNS server for an individual query invocation using an IP address, a hostname, or either form with an explicit port.
- **FR-001**: The system MUST allow a user to specify a DNS server for an individual query invocation with the `-r` option using the format `[ip/hostname][:port]`.
- **FR-002**: When a DNS server is specified, the system MUST send all DNS record lookups for that invocation through the specified server.
- **FR-002**: When the user omits the port in the `-r` value, the system MUST use the standard DNS service port for the selected server.
- **FR-003**: When no DNS server is specified, the system MUST preserve the current default DNS lookup behavior.
- **FR-004**: The system MUST clearly indicate in both readable and structured output whether the query used the default DNS lookup path or a user-specified DNS server.
- **FR-005**: The system MUST identify the user-specified DNS server in the output whenever an override is used.
- **FR-006**: The system MUST validate the supplied DNS server value before executing lookups and MUST return actionable feedback when the value is malformed.
- **FR-007**: If the specified DNS server cannot be reached or does not respond, the system MUST report that failure explicitly and MUST NOT silently fall back to a different DNS server.
- **FR-008**: The system MUST preserve existing DNS record coverage and partial-failure behavior when a user-specified DNS server is used, including returning available non-DNS results when DNS lookups fail.
- **FR-009**: The system MUST explicitly mark DNS lookup failures in the output when a specified DNS server fails but non-DNS query sources still succeed.
- **FR-010**: DNS server selection MUST apply only to DNS lookups and MUST NOT change how the domain input itself is interpreted for the query.

### Key Entities *(include if feature involves data)*

- **Query Target**: The domain value supplied by the user and the normalized domain actually evaluated by the command.
- **DNS Server Selection**: The DNS lookup source for a single invocation, represented as either the system default lookup path or a user-specified `-r` value in the format `[ip/hostname][:port]`.
- **DNS Lookup Result**: The returned record sets and any per-record failures associated with the selected DNS server.

### Assumptions

- Users need to choose one DNS server per query invocation, not a pool or ordered fallback list.
- This feature changes DNS lookup routing only; non-DNS data sources keep their current behavior.
- Existing command success, partial-success, and failure semantics remain unchanged aside from using the selected DNS server for DNS lookups.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In at least 95% of tests with a reachable user-specified DNS server, users receive a completed query result within 5 seconds under normal network conditions.
- **SC-002**: In usability checks, at least 90% of users who need a non-default resolver can complete a query with a specified DNS server on their first attempt.
- **SC-003**: In 100% of test cases where different DNS servers produce different answers, the output clearly identifies which DNS server produced the reported DNS results.
- **SC-004**: In 100% of malformed or unreachable DNS server test cases, users receive explicit feedback and the system does not silently use a different DNS server.
