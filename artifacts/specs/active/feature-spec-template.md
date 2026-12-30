# SPEC-XXX: <Feature Title>
<!-- SPEC suffix must match its parent PRD suffix. PRD/SPEC/FR/NFR suffixes use at least three digits and may grow beyond 999. -->
- **Parent PRD:** PRD-XXX (`artifacts/prds/prd-XXX-<slug>.md`)
- **Target Capabilities:** CAP-XX (`baseline/cap-XX-<slug>.md`), CAP-YY (`baseline/cap-YY-<slug>.md`)
- **Status:** Draft | Ready for Dev | In Verification | Merged | Abandoned
- **Target Release:** Unscheduled | vX.Y *(leave `Unscheduled` until estimation is complete)*

> **Template Rules:**
> - FR/NFR IDs use the next unclaimed number inside the target CAP range. Numeric suffixes may exceed three digits (for example, `FR-1000`); never reuse or renumber claimed IDs.
> - **`[MANDATORY]`** sections must always be populated.
> - **`[CONDITIONAL]`** sections must be populated if the feature touches that area; otherwise keep the header and write `N/A — <brief reason>`.
> - **`[RECOMMENDED]`** sections should be included whenever external inputs, concurrency, or failure modes exist.

## 1. Feature Summary & Behavioral Flow `[MANDATORY]`
<Brief description of the end-to-end user/system workflow and how it extends existing baseline behavior.>

- **Spec-Level Non-Goals:** <Explicitly state technical behaviors excluded from this spec to prevent scope creep, e.g., "Batch updates are out of scope; single-item mutation only.">

## 2. PRD-to-SPEC Coverage Matrix `[MANDATORY]`
> Copy every concrete bullet from the parent PRD's `In Scope` section into this table verbatim. Map each outcome to one or more requirement IDs defined below. Every mapped requirement must have testable acceptance criteria or a verification method. Do not include PRD `Out of Scope` items.

| PRD In-Scope Outcome (verbatim) | Mapped SPEC Requirement IDs | Coverage / Verification Reference |
| :--- | :--- | :--- |
| <Copy one PRD in-scope outcome> | `FR-XXX`, `NFR-XXX` | <Acceptance criteria or verification method section/reference> |

## 3. User Scenarios & Testing `[MANDATORY]`
> Prioritize end-to-end user/system journeys independently testable as vertical slices.
> Map each scenario to its target `CAP-XX` and the `FR-XXX`/`NFR-XXX` IDs defined in Sections 5–6.

### Scenario US-1: <Short Title> (Priority: P1)
- **Target Capabilities:** `CAP-XX`, `CAP-YY`
- **Mapped Requirements:** `FR-XXX`, `NFR-XXX`
- **Why this priority:** <1-line user/business impact>
- **Independent Test:** <How QA/engineering can verify this scenario alone>
- **Acceptance Scenarios:**
  1. **Given** <initial state>, **When** <user/system action>, **Then** <expected outcome>.
  2. **Given** <edge/failure state>, **When** <action>, **Then** <expected fallback/error>.

## 4. Interface Contracts, Data Schemas & State Lifecycle `[CONDITIONAL]`
> Include if adding/modifying APIs, IPC messages, config keys, or state machines. Otherwise mark `N/A — No changes to baseline interfaces, schemas, or state machines.`

### 4.1 API / IPC / Protocol Endpoints `[CONDITIONAL]`

| Interface | Method / Command | Path / Socket / Topic | Auth / Role | Request Schema | Response / Error Codes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `<REST / IPC / ONVIF>` | `<POST / GET / CALL>` | `</api/v1/resource>` | `<Admin / Operator>` | `<Schema ref>` | `<200, 400, 401, 409>` |

### 4.2 Data Models & Persistent Configuration `[CONDITIONAL]`
- **Payload / Struct Schema (`<SchemaName>`):**
  ```json
  {
    "field_name": "<type | unit | bounds | required/optional>"
  }
  ```
- **Persistent Config / Storage Keys:**

  | Key / Parameter | Type | Default | Bounds / Allowed Values |
  | :--- | :--- | :--- | :--- |
  | `<config.key_name>` | `<uint32 / bool / string>` | `<default>` | `<min..max or enum>` |

### 4.3 State Machine & Lifecycle Transitions `[CONDITIONAL]`
> Define valid states and allowed transitions for stateful workflows, sessions, or daemons.

| Current State | Trigger / Event | Guard Condition | Next State | Side Effect / Action |
| :--- | :--- | :--- | :--- | :--- |
| `IDLE` | `<Start command>` | `<Valid config>` | `ACTIVE` | `<Initialize resource>` |
| `ACTIVE` | `<Fault / Timeout>` | `<Retry count >= max>` | `ERROR` | `<Release resource, emit fault>` |

## 5. Delta Functional Requirements (Grouped by Target Capability) `[MANDATORY]`
> Tags: `[NEW]` | `[MODIFIED]` (cite prior behavior) | `[DEPRECATED]` (cite replacement)
>
> **Requirement Syntax Rules (Mandatory):**
> - **Frontend / UI & External Interfaces — Gherkin:** Use `Given / When / Then` scenarios for observable user workflows, UI states, and external API/protocol interactions.
> - **Backend / Core Logic / Daemons — EARS:** Use Easy Approach to Requirements Syntax (`When <trigger>, the system shall <response>`, `If <unwanted condition>, then the system shall <response>`, `While <state>, the system shall <response>`).
> - **System-Wide & Cross-Cutting — Ubiquitous / State-Driven:** Use `While <operational context/state>, the system must <invariant>` (or `The system must <invariant>` for always-on constraints).

### Target: CAP-XX (<Capability Domain>)
- **FR-XXX** `[NEW]`: *(Frontend / UI or External Interface — Gherkin)*
  - **Acceptance Criteria:**
    ```gherkin
    Given <precondition>
    When <user action or external interface call>
    Then <expected observable result>
    And <error/edge-case behavior if invalid input or timeout>
    ```

- **FR-YYY** `[NEW]`: *(Backend / Core Logic / Daemon — EARS)*
  - **Requirement:** `When <trigger>, the system shall <behavior and observable output>.`
  - **Edge/Error Case:** `If <fault/invalid condition>, then the system shall <fallback or error response>.`
  - **Acceptance Criteria:** <Testable verification condition>.

- **FR-ZZZ** `[MODIFIED | replaces v1.0 behavior]`:
  - **Requirement:** <Updated requirement statement using the syntax rule for its layer>.
  - **Change Note:** <Exact delta from current `baseline/cap-XX` definition>.
  - **Acceptance Criteria:** <Testable verification condition>.

## 6. Delta Non-Functional Requirements `[CONDITIONAL]`
> Include if the feature impacts latency, RAM/flash budgets, CPU, throughput, or resource limits. Otherwise mark `N/A — Governed by existing baseline NFRs.`
> For system-wide and cross-cutting NFRs, use: `While <operational context>, the system must <measurable constraint>.`

- **NFR-XXX** `[NEW | Target: CAP-XX]`:
  - **Constraint:** `While <system state/context>, the system must <measurable latency, memory, storage, throughput, or security rule>.`
  - **Verification Method:** <Benchmark / automated test / static check>.

## 7. Security, Compatibility & Observability `[CONDITIONAL]`
> Include subsections touched by this feature; mark untouched subsections `N/A`.

### 7.1 Access Control & Data Protection `[CONDITIONAL]`
- **Authorization / RBAC:** `The system must restrict <operation/endpoint> to <authorized roles/identities> and reject unauthorized callers with <403 Forbidden / EACCES>.`
- **Sensitive Data Handling:** `The system must <encrypt at rest/in transit> and must not log <credentials, tokens, keys, or PII> in plaintext.`

### 7.2 Backward Compatibility & Migration `[CONDITIONAL]`
- **Upgrade / Legacy Behavior:** <How the system handles existing stored configuration, older client requests, or missing fields during upgrade/downgrade.>
- **Deprecation Policy:** <Timeline or version window before `[DEPRECATED]` interfaces are removed, if applicable.>

### 7.3 Observability & Diagnostics `[CONDITIONAL]`
- **Audit & Fault Logs:** `When <critical state transition, security failure, or fault> occurs, the system shall emit a structured log entry at <INFO | WARN | ERROR> level containing <event_id, correlation_id, reason_code>.`
- **Metrics / Health Telemetry:** <Counters, gauges, or diagnostic status fields exposed for monitoring and QA verification.>

## 8. Interface & State Edge Cases `[RECOMMENDED]`
> Include whenever external inputs, network drops, timeouts, or concurrent operations can fail.

| Scenario / Input | Expected System Behavior | Error Code / Response |
| :--- | :--- | :--- |
| <e.g., Connection drop mid-operation> | <Rollback to previous state> | `<Error code>` |
| <e.g., Concurrent duplicate request> | <Reject second request> | `<409 Conflict>` |

## 9. Assumptions & Spec-Level Open Questions `[MANDATORY — Gate]`
> Must be resolved and cleared before transitioning status to `Ready for Dev`.

- **Assumption:** <Explicitly stated assumption>
- **Open Question:** <Must be resolved before `Status: Ready for Dev`>
