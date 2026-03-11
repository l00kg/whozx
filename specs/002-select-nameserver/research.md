# Research: User-Selected DNS Server

## Decision: Expose DNS server selection as `-r [ip/hostname][:port]`

**Rationale**:
- Keeps resolver selection opt-in and preserves the zero-config default path.
- A short flag suits CLI usage during troubleshooting where brevity matters.
- The `[ip/hostname][:port]` shape covers public resolver IPs and local or named resolvers without introducing multiple flags.

**Alternatives considered**:
- `--resolver` only: clearer but less efficient for frequent CLI use.
- Separate `--resolver-host` and `--resolver-port`: more explicit but higher cognitive load.
- IP-only input: simpler validation but excludes common hostname-based resolver workflows.

## Decision: Parse the resolver override into host and optional port before DNS lookup execution

**Rationale**:
- Keeps CLI validation errors actionable and separate from network failures.
- Allows a consistent internal representation for both text and JSON output.
- Supports defaulting to the standard DNS port when the user omits a port.

**Alternatives considered**:
- Pass the raw string directly into the DNS client: simpler initially but pushes parsing ambiguity into transport setup.
- Support protocol prefixes such as `udp://` or `tcp://`: unnecessary scope for the current feature.

## Decision: Apply the resolver override only to DNS lookups and leave RDAP unchanged

**Rationale**:
- Matches the feature request and avoids coupling resolver choice to unrelated upstream sources.
- Preserves existing partial-failure behavior and exit-code semantics.
- Limits implementation risk to the DNS path already isolated in the codebase.

**Alternatives considered**:
- Route all network traffic through the selected host: not aligned with the feature intent.
- Fail the whole command if DNS fails: conflicts with the constitution's partial-failure resilience rule.

## Decision: Surface the effective resolver in both text and JSON output

**Rationale**:
- Makes troubleshooting reproducible when different resolvers return different answers.
- Prevents ambiguity about whether the override was applied.
- Supports contract testing for the new CLI behavior.

**Alternatives considered**:
- Show the resolver only in text output: insufficient for automation and JSON consumers.
- Omit the resolver from output and rely on command history: weak auditability and harder debugging.

## Decision: Validate malformed resolver values before lookup, but treat unreachable resolvers as lookup failures

**Rationale**:
- Malformed input is a user error and should fail fast with clear guidance.
- Reachability is a runtime condition and should preserve partial results when RDAP succeeds.
- This separation aligns with current input-validation and partial-failure semantics.

**Alternatives considered**:
- Treat all resolver issues as the same class of error: less precise and harder to test.
- Silently fall back to the system resolver: violates explicit-failure requirements.
