# domain-glossary.md — Access Control & Time Attendance (Embedded Linux)

> **Purpose:** Shared domain definitions, roles, state machines, and compliance rules for all PRDs (`PRD-XXX.md`). When a PRD uses any term below, the Spec Agent MUST apply these exact technical and behavioral rules.

---

## 1. User Roles & Permissions (RBAC)
Every web UI screen, REST endpoint, and device menu action MUST enforce these role boundaries:

| Role | ID | Device Console (LCD/Keypad) | Web UI & REST API |
| :--- | :--- | :--- | :--- |
| **Super Admin** | `ROLE_ADMIN` | Full access (User enrollment, network, relay/door config, logs, factory reset, firmware upgrade). | Full Read/Write across all endpoints and system settings. |
| **HR / Enrollment Officer** | `ROLE_OPERATOR` | Can enroll/edit/delete employees and credentials (Card/PIN/Biometric). Blocked from network, relay, and system settings. | Read/Write on `/users`, `/credentials`, and `/attendance-logs`. Read-only on device status. |
| **Auditor** | `ROLE_AUDITOR` | Read-only access to local event/audit logs. | Read-only access to `/attendance-logs`, `/access-logs`, and `/audit-logs`. No config write access. |
| **End User (Employee)** | `ROLE_USER` | Can only present credentials (Card/PIN/Biometric) for authentication/punching. No menu access. | No Web UI or API access. |

---

## 2. Core Domain Entities
Use these exact entity names and identifier formats across `SPEC.md`, JSON schemas, and C structs:

* **User (`user_id`):** An enrolled individual (alphanumeric string, `1–32` chars, unique). Holds profile metadata, active status (`ACTIVE` / `SUSPENDED`), validity window (`valid_from`, `valid_to`), and linked credentials.
* **Credential:** An authentication factor bound to a `user_id`:
  * **RFID Card (`card_uid`):** Hex string (`4–10` bytes, e.g., `04A2B19C`), Wiegand/CSN normalized.
  * **PIN (`pin_hash`):** `4–8` digit numeric passcode; MUST be stored salted/hashed (never plaintext).
  * **Biometric Template (`bio_tpl`):** Proprietary or ISO/IEC 19794 / STQC-compliant fingerprint/face template blob.
* **Authentication Mode (`auth_mode`):** Rule governing door unlock / punch acceptance:
  * `ANY`: Any single enrolled credential succeeds (e.g., Card OR Biometric).
  * `MULTI_FACTOR`: Requires two distinct factors within `10s` (e.g., Card + PIN or Card + Biometric).
* **Attendance Punch (`punch_event`):** A timestamped record of a valid user verification containing `event_id` (monotonic `uint64`), `user_id`, `timestamp_utc` (ISO-8601 / Unix epoch), `auth_factor_used`, `punch_direction` (`IN`, `OUT`, `AUTO`), and `sync_state` (`PENDING`, `SYNCED`).
* **Access Decision (`access_result`):**
  * `GRANTED`: Valid user + valid credential + within active schedule/validity window.
  * `DENIED_UNKNOWN`: Unrecognized credential.
  * `DENIED_EXPIRED`: Valid credential, but current RTC time is outside `[valid_from, valid_to]`.
  * `DENIED_SCHEDULE`: Valid user, but access is restricted by assigned Time Zone / Shift schedule.
  * `DENIED_MULTI_TIMEOUT`: First factor accepted, second factor not presented within `10s`.

---

## 3. Hardware & Door Control Terms
* **Door Unlock / Relay Trigger:** Energizing the strike/magnetic lock GPIO relay for `unlock_duration_sec` (default: `5s`, configurable `1–60s`), followed by automatic de-energization.
* **Door Sensor (DPS):** Digital input monitoring physical door state (`CLOSED`, `OPEN`, `FORCED_OPEN` if opened without `GRANTED` event, `HELD_OPEN` if open longer than `max_open_sec`).
* **REX (Request to Exit):** Local push-button input inside the secure zone that triggers a Door Unlock and logs an `EXIT_BUTTON` event without requiring user authentication.
* **Tamper Switch:** Enclosure optical/mechanical switch; triggering immediately logs a high-priority `TAMPER_ALARM` audit event and alerts the host server.

---

## 4. Storage, Persistence & Offline Behavior
Because the device runs on Embedded Linux with constrained NAND/NOR flash and intermittent network connectivity:

* **Apply vs. Persist:**
  * **Apply:** Load updated parameters into active daemon memory (`tmpfs` / runtime structs) within `2s` without interrupting active door/punch operations.
  * **Persist:** Commit configuration or user records to non-volatile flash using **atomic write-and-rename** (`write -> fsync -> rename`) to prevent corruption during sudden power loss. Minimize flash erase cycles by batching non-critical writes.
* **Offline-First Buffering (Store-and-Forward):**
  * All `punch_event` and `access_result` records MUST be written to the local circular/ring storage queue immediately upon occurrence, regardless of network status (`ETH0` or `4G/PPP0`).
  * **FIFO Sync:** When server connectivity is restored, background sync drains `PENDING` records in strict chronological (`event_id`) order in batches (default: `50` records/request) and marks them `SYNCED` only upon receiving HTTP `200 OK` / server ACK.
  * **Storage Full Policy:** When local log capacity reaches `90%`, emit `LOG_CAPACITY_WARN`. At `100%`, overwrite oldest `SYNCED` records first; never overwrite `PENDING` (unsynced) records unless explicitly configured in `RING_OVERWRITE` mode.
* **Time Synchronization (`RTC` + `NTP`):**
  * All events are stamped using the hardware RTC in **UTC**. Display layers convert to configured local timezone offset. If NTP drifts by `>2s`, slew or step RTC and log a `TIME_SYNC_ADJUST` audit event.

---

## 5. Security & Compliance Baselines
* **STQC / Regulatory Baseline:**
  * All administrative sessions (Web UI / REST API) MUST use TLS 1.2+ (HTTPS).
  * Sensitive fields (`pin_hash`, `bio_tpl`, Wi-Fi/APN passwords, API tokens) are **write-only** over REST APIs (never returned in `GET` payloads; mask as `"********"` in UI).
  * Every configuration change, user enrollment/deletion, and failed admin login MUST generate an immutable `audit_log` entry recording `actor_id`, `source_ip`, `timestamp_utc`, and `action`.

---

## 6. Standard UI & API Conventions
* **UI Feedback Latency:** Physical reader/biometric feedback (LED + buzzer + LCD banner) MUST occur within `500ms` of credential capture (`Green` + short beep for `GRANTED`; `Red` + double beep for `DENIED_*`).
* **Async Operations:** Long-running tasks (firmware upload, bulk user import, 4G APN restart, server sync trigger) return `202 Accepted` with `{ "job_id": "<id>", "status": "IN_PROGRESS" }`. UI polls `/api/v1/jobs/{job_id}` every `2s` with a `15s` timeout fallback.
* **Standard Error Codes:**
  * `ERR_INVALID_PARAM` (`400`): Input fails format, length, or range validation.
  * `ERR_UNAUTHORIZED` (`401` / `403`): Missing token or insufficient role (`ROLE_*`).
  * `ERR_DUPLICATE_ID` (`409`): `user_id` or `card_uid` already registered.
  * `ERR_STORAGE_FULL` (`507`): Flash quota for users/templates/logs exhausted.
  * `ERR_HW_BUSY` (`503`): Biometric sensor, RFID reader, or modem daemon is busy or unresponsive.
