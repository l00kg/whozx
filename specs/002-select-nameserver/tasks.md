# Tasks: User-Selected DNS Server

**Input**: Design documents from `/specs/002-select-nameserver/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Tests are included because the project constitution requires regression coverage proportional to risk for CLI behavior, contracts, and DNS client logic.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g. US1, US2, US3)
- Every task includes an exact file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare shared constants for resolver-aware implementation

- [X] T001 Add resolver default-port and display constants in src/whozx/config.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core resolver plumbing that MUST be complete before any user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T002 Add `DNSResolverSelection` and resolver-aware report fields in src/whozx/models.py
- [X] T003 [P] Add resolver parsing and normalization helpers for `-r [ip/hostname][:port]` in src/whozx/input_parser.py
- [X] T004 [P] Add resolver-specific validation error types in src/whozx/errors.py
- [X] T005 Add resolver host/port override support to the DNS client in src/whozx/dns_client.py
- [X] T006 Add resolver metadata assembly and default resolver selection handling in src/whozx/report.py
- [X] T007 Update shared report fixtures for resolver-aware outputs in tests/conftest.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Query Through A Specific DNS Server (Priority: P1) 🎯 MVP

**Goal**: Let users run a query with `-r` so DNS lookups go through the selected resolver and the effective resolver is shown in output

**Independent Test**: Run `python main.py -r 8.8.8.8 example.com` and `python main.py -r google.dns example.com --json`; verify DNS lookups use the selected resolver and the output includes the effective resolver details

### Tests for User Story 1

- [X] T008 [P] [US1] Add unit coverage for resolver override application in tests/unit/test_dns_client.py
- [X] T009 [P] [US1] Add integration coverage for `-r` custom resolver queries in tests/integration/test_cli_resolver_override.py
- [X] T010 [P] [US1] Extend the JSON contract for resolver output in tests/contract/test_domain_report_json_contract.py

### Implementation for User Story 1

- [X] T011 [US1] Add the `-r` CLI option and pass resolver input into `QueryInput` in src/whozx/cli.py
- [X] T012 [US1] Render override resolver metadata in text and JSON output in src/whozx/formatters.py

**Checkpoint**: User Story 1 should be fully functional and independently testable

---

## Phase 4: User Story 2 - Keep Default Behavior When No Server Is Specified (Priority: P2)

**Goal**: Preserve the current zero-config command path when `-r` is omitted while still making the default resolver path explicit in output

**Independent Test**: Run `python main.py example.com` and `python main.py example.com --json`; verify the command behaves as before, uses the default resolver path, and reports that resolver mode explicitly

### Tests for User Story 2

- [X] T013 [P] [US2] Add integration regression coverage for the default resolver flow in tests/integration/test_cli_default_resolver.py
- [X] T014 [P] [US2] Add JSON regression coverage for default resolver metadata in tests/integration/test_cli_json_output.py

### Implementation for User Story 2

- [X] T015 [US2] Emit default resolver selection metadata when `-r` is absent in src/whozx/report.py
- [X] T016 [US2] Keep the default command path unchanged while adding optional `-r` help text in src/whozx/cli.py

**Checkpoint**: User Story 2 should be independently testable without using a resolver override

---

## Phase 5: User Story 3 - Receive Clear Feedback For Invalid Or Unreachable Servers (Priority: P3)

**Goal**: Reject malformed resolver values early and keep explicit DNS failure reporting when the selected resolver is unreachable

**Independent Test**: Run the command with malformed `-r` input and with an unreachable resolver; verify malformed input fails fast, unreachable resolvers do not fall back silently, and RDAP output remains available when DNS fails

### Tests for User Story 3

- [X] T017 [P] [US3] Add unit coverage for malformed resolver values in tests/unit/test_input_parser.py
- [X] T018 [P] [US3] Add integration coverage for malformed `-r` input in tests/integration/test_cli_invalid_resolver.py
- [X] T019 [P] [US3] Add integration coverage for unreachable resolver partial failures in tests/integration/test_cli_unreachable_resolver.py

### Implementation for User Story 3

- [X] T020 [US3] Enforce malformed `-r` validation and normalized error messages in src/whozx/input_parser.py
- [X] T021 [US3] Preserve explicit DNS lookup errors without fallback for unreachable resolvers in src/whozx/dns_client.py
- [X] T022 [US3] Route resolver validation failures through existing CLI error handling in src/whozx/cli.py

**Checkpoint**: User Story 3 should be independently testable for both invalid-input and runtime-failure cases

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Finalize docs and run full validation across all stories

- [X] T023 [P] Update resolver usage examples and behavior notes in README.md
- [X] T024 [P] Align the verification steps with final CLI syntax in specs/002-select-nameserver/quickstart.md
- [X] T025 Run pytest and ruff check targets defined in pyproject.toml

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1: Setup**: No dependencies
- **Phase 2: Foundational**: Depends on Phase 1 and blocks all user stories
- **Phase 3: US1**: Depends on Phase 2
- **Phase 4: US2**: Depends on Phase 2
- **Phase 5: US3**: Depends on Phase 2
- **Phase 6: Polish**: Depends on all completed stories that are in scope for the release

### User Story Dependencies

- **US1 (P1)**: Starts immediately after Foundational and is the MVP slice
- **US2 (P2)**: Starts after Foundational and stays independently testable because it validates the no-override path
- **US3 (P3)**: Starts after Foundational and stays independently testable because it focuses on invalid and unreachable resolver handling

### Recommended Completion Order

1. Finish Phase 1 and Phase 2
2. Deliver US1 as the MVP
3. Deliver US2 to lock in zero-config behavior
4. Deliver US3 to harden failure handling
5. Finish Phase 6 validation and documentation

### Parallel Opportunities

- T003 and T004 can run in parallel after T002
- T008, T009, and T010 can run in parallel for US1
- T013 and T014 can run in parallel for US2
- T017, T018, and T019 can run in parallel for US3
- T023 and T024 can run in parallel during Polish

---

## Parallel Example: User Story 1

```bash
# Launch US1 tests together after foundational work:
Task: "Add unit coverage for resolver override application in tests/unit/test_dns_client.py"
Task: "Add integration coverage for -r custom resolver queries in tests/integration/test_cli_resolver_override.py"
Task: "Extend the JSON contract for resolver output in tests/contract/test_domain_report_json_contract.py"
```

## Parallel Example: User Story 2

```bash
# Launch US2 regressions together:
Task: "Add integration regression coverage for the default resolver flow in tests/integration/test_cli_default_resolver.py"
Task: "Add JSON regression coverage for default resolver metadata in tests/integration/test_cli_json_output.py"
```

## Parallel Example: User Story 3

```bash
# Launch US3 failure-path tests together:
Task: "Add unit coverage for malformed resolver values in tests/unit/test_input_parser.py"
Task: "Add integration coverage for malformed -r input in tests/integration/test_cli_invalid_resolver.py"
Task: "Add integration coverage for unreachable resolver partial failures in tests/integration/test_cli_unreachable_resolver.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Validate `-r` override behavior independently before expanding scope

### Incremental Delivery

1. Build shared resolver plumbing once in Phase 2
2. Deliver US1 for explicit resolver selection
3. Deliver US2 for the default resolver path
4. Deliver US3 for invalid and unreachable resolver handling
5. Finish with documentation and full regression validation

### Parallel Team Strategy

1. One engineer completes Phase 1 and Phase 2
2. After Phase 2:
   - Engineer A takes US1
   - Engineer B takes US2
   - Engineer C takes US3
3. Merge back for Polish after each story passes its independent tests

---

## Notes

- All tasks follow the required checklist format with task ID, optional `[P]`, optional story label, and exact file path
- Tests should fail before implementation changes are made
- US1 is the recommended MVP scope
- Avoid silent fallback behavior when the selected resolver fails
