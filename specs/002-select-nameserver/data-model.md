# Data Model: User-Selected DNS Server

## QueryInput

### Purpose

Represents one CLI invocation after argument parsing and normalization.

### Fields

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `raw_input` | string | Yes | Domain or subdomain value supplied by argument or stdin. |
| `input_source` | enum | Yes | Must remain `arg` or `stdin`. |
| `json_output` | boolean | Yes | Controls structured output mode. |
| `retry_count` | integer | Yes | Existing bounds remain unchanged. |
| `retry_delay_seconds` | number | Yes | Existing bounds remain unchanged. |
| `requested_at_utc` | datetime | Yes | Request timestamp. |
| `dns_server_raw` | string | No | Raw `-r` value in the format `[ip/hostname][:port]`. Empty or absent means default resolver. |

### Validation

- `dns_server_raw` must be absent or match one of:
  - IPv4 address
  - IPv6 address
  - hostname
  - any of the above with an explicit port
- Missing port means the standard DNS service port is used.
- Malformed values are rejected before DNS lookups begin.

## DNSResolverSelection

### Purpose

Represents the effective DNS lookup target for one invocation.

### Fields

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `mode` | enum | Yes | `default` or `override`. |
| `host` | string | No | Present when `mode` is `override`. |
| `port` | integer | No | Present when `mode` is `override`; defaults to standard DNS port when not supplied by the user. |
| `display_value` | string | Yes | User-visible representation of the resolver used for the invocation. |

### Lifecycle

1. Start as `default` when `-r` is absent.
2. Parse into `override` when `-r` is present and valid.
3. Remains attached to the report output for traceability regardless of DNS success or failure.

## DomainReportOutput

### Purpose

Canonical report payload rendered to text or JSON.

### Fields

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `domain` | object | Yes | Existing domain metadata. |
| `resolver` | object | Yes | Effective DNS resolver selection for this invocation. |
| `dns` | object | Yes | Existing record sets plus per-record errors. |
| `rdap` | object | Yes | Existing RDAP payload. |

### Relationships

- `resolver` describes how `dns` was queried.
- `rdap` remains independent from `resolver`.
- Exit code logic continues to derive from `dns` and `rdap` success/failure state.

## DNS Lookup Result

### Purpose

Captures returned DNS record sets and failures for the effective resolver.

### Fields

| Field | Type | Required | Rules |
|-------|------|----------|-------|
| `a`, `aaaa`, `ns`, `mx`, `txt`, `caa`, `soa` | list[string] | Yes | Existing per-type values. |
| `errors` | map[string,string] | Yes | Per-record-type lookup failures, including failures caused by an unreachable selected resolver. |

### State Rules

- A malformed resolver never produces a DNS lookup result because validation stops execution first.
- A reachable resolver with no answer for a record type produces an empty list for that type.
- An unreachable or failing resolver records explicit per-type errors and may coexist with successful RDAP data.
