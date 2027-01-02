# Repository Configuration

Maintain the repository-wide engineering constraints here. Agents must read this file before drafting or updating a Feature SPEC.

## Target Stack and Platform
- **Configured stack/platform:**
  - **Architecture & CPU:** ARM32 @ 1.0 GHz
  - **Operating System:** Embedded Linux OS (Buildroot / BusyBox / `init.d`)
  - **Primary Language:** C (system daemons, hardware/IPC interfaces, performance-critical services) alongside embedded Web UI frontend and backend services
  - **Hardware Interfaces:** USB 2.0 Host Port (500 mA standard power budget), Ethernet, local device UI, and network sync services

## System and Resource Constraints
- **Configured constraints:**
  - **RAM Budget:** 512 MB total system RAM (daemons and new features must minimize resident set size, avoid dynamic memory fragmentation, and operate within strict per-process memory caps)
  - **Flash Storage Budget:** 256 MB total non-volatile flash (strict binary footprint limits; avoid unnecessary flash writes to prevent wear and preserve storage headroom)
  - **CPU Budget:** Single/multi-core ARM32 @ 1.0 GHz (avoid heavy polling loops, bloated runtimes, or high-CPU background tasks that could degrade real-time access control or punch capture latency)
  - **USB Peripheral Power & Bandwidth:** USB 2.0 Host interface constrained to 480 Mbps max signaling and 500 mA bus power limit

## Compliance and Security Standards
- **Configured standards and controls:**
  - **Network & Transport Encryption:** All communication between door controllers, readers, and the central server must use strong encryption (such as TLS 1.2/1.3 and AES-GCM-256), avoiding cleartext protocols like HTTP or Telnet.
  - **IoT & Firmware Hardening:** Devices must pass IoT VAPT checks—no hardcoded/default admin credentials, disabled unused ports/SSH, signed firmware updates, and physical tamper detection alerts.
  - **Application & API Security:** Web portals and mobile apps used for attendance/visitor management must be tested against OWASP Top 10 vulnerabilities (e.g., SQL injection, broken access control, insecure APIs).
  - **CERT-In Guideline:** Systems must maintain synchronized NTP logs for at least 180 days and comply with incident reporting rules if deployed in regulated Indian sectors (banking, government, critical infrastructure).
  - **Credential & Secret Protection:** Sensitive parameters (e.g., SIM PINs, APN credentials, tokens, keys) must be encrypted/protected at rest, transmitted securely, masked in UI/exports, and never logged in plaintext
  - **Access Control & Hardening:** Enforce role-based access control (RBAC) on Web UI and external interfaces, validate all external inputs (USB descriptors, network payloads, UI fields), and maintain tamper/audit logging for security-relevant events

Replace every placeholder with concrete repository-specific information before SPEC work begins. If a category does not apply, write `N/A` and briefly explain why. Feature PRDs may add feature-specific detail or tighter constraints; resolve any conflict with this repository configuration before marking a SPEC `Ready for Dev`.
