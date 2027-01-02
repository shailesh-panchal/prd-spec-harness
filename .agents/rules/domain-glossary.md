# domain-glossary.md — COSEC PANEL200 (Access Control)

> **Purpose:** Shared domain definitions, roles, operational states and verified product behavior for PANEL200 PRDs. The Spec Agent MUST use these terms consistently and apply documented behavior only where relevant to the approved PRD.

**Version:** 0.2.0 (Draft)  
**Source:** COSEC PANEL200 System Manual, Version 44, 8 December 2026. References use printed manual pages.

**Agent guardrail:** Do not invent role IDs, API paths, schemas, timers, defaults or implementation contracts. Qualify mode, SDK and device variant. Raise an Open Question (OQ) for material ambiguity or conflict with the PRD. This glossary does not expand scope.

---

## 1. User Roles & Permissions (RBAC)

Management account permissions and physical access privileges are separate. The manual documents the following accounts and personas (pp. 1, 454–461).

| Role / Persona | ID / Canonical Label | Device Console | Web UI & REST API |
| :--- | :--- | :--- | :--- |
| **Admin** | `Admin` (account label) | Device-specific rights require verification. | Predefined account; assigned rights cannot be edited. |
| **HRD** | `HRD` (account label) | Not established by this manual. | Predefined account; assigned rights cannot be edited. |
| **Operator** | `Operator` (account label) | Not established by this manual. | Predefined account; assigned rights cannot be edited. |
| **User-defined account** | User Name / User Type | Not established by this manual. | Configurable Access Rights; Admin-type custom accounts initially have all rights enabled. |
| **System Engineer** | SE (persona) | Installation and configuration responsibilities. | Actual permissions depend on account rights. |
| **System Administrator** | Operational persona | Monitoring and administration responsibilities. | Actual permissions depend on account rights. |
| **User** | Access-control user | Presents enrolled credentials; applicable device functions depend on configuration. | User profile is not itself a management login. |

* **Access Rights:** Main-tab rights govern visibility of the tab and its sub-tabs. Dashboard View, Dashboard Actions, Users and Enrollment Authorization are distinct rights; specific dashboard actions require the documented rights (pp. 455–461).
* Account labels above are not verified internal role IDs. REST authorization mappings require technical confirmation.

---

## 2. Core Domain Entities

### Product Architecture & Operating Modes

* **COSEC PANEL200:** Multi-door access controller that coordinates connected doors and advanced access control. PANEL, PANEL200; do not confuse with legacy Panel or Panel Lite. *(Manual pp. 3–8.)*
* **Standalone Mode:** Operating mode in which PANEL200 acts as an independent site controller with embedded web software. No external server required for access control. *(Manual pp. 5–6.)*
* **COSEC-Server Mode:** Operating mode in which PANEL200 bridges the COSEC application and connected doors and synchronizes them. Server Mode; local configuration generally read-only, with documented exceptions. *(Manual pp. 1, 7.)*
* **Third Party-Server Mode:** Operating mode integrating PANEL200 access features with third-party server software. Third Party Mode; SDK2 only. *(Manual pp. 5, 8.)*
* **Jeeves:** Embedded web configuration interface of PANEL200. Panel GUI; not the COSEC server GUI. *(Manual pp. 17.)*
* **SDK1 / SDK2:** Versions of the embedded SDK with different feature availability. Do not assume SDK2 features are available on SDK1; downgrade from SDK2 to SDK1 is unsupported. *(Manual pp. 5, 9–12.)*
* **Setup Wizard:** Guided configuration interface for basic, network, device, access rule and user settings. Standalone Mode; not a separate configuration store. *(Manual pp. 23, 27–28.)*


### Users & Credentials

* **System Engineer:** Person responsible for installation, maintenance and system configuration. SE; operational persona, not necessarily a login role. *(Manual pp. 1.)*
* **System Administrator:** Person responsible for monitoring and managing the configured system. Operational persona; distinguish from Admin account. *(Manual pp. 1.)*
* **User:** Person represented by an access-control user profile. Not synonymous with a web login account. *(Manual pp. 275–290.)*
* **User ID:** Identifier of a configured access-control user. Distinguish from User Name and account User Name. *(Manual pp. 276.)*
* **User Account:** Account used to access PANEL200 management functions. Account Management > Users; distinct from Users > User Configuration. *(Manual pp. 454.)*
* **User Type:** Account classification determining management access rights. Not Functional Group or Access Group. *(Manual pp. 454.)*
* **Admin / HRD / Operator:** Predefined management accounts with assigned access rights. Admin also appears as a Functional Group name; qualify context. *(Manual pp. 454.)*
* **Access Rights:** Permissions assigned to a management account. Not physical access privileges. *(Manual pp. 454.)*
* **Credential:** Authentication input associated with a user, such as card, finger, palm or face. Not a User ID or an access policy. *(Manual pp. 276, 302–307.)*
* **Enrollment:** Process of registering credentials for a user. Not equivalent to creating a user profile or authorizing credentials. *(Manual pp. 302–307, 313.)*
* **Authorization:** Approval of enrolled credentials where the enrollment authorization mechanism applies. Pending, Authorized, Rejected; documented face-enrollment exception. *(Manual pp. 313.)*
* **Blocked User:** User whose credentials are deactivated due to applicable access policies without deleting user information. Blocked is not Deleted; distinguish from Inactive. *(Manual pp. 299.)*
* **Inactive User:** User in a disabled state. Inactive (disabled); not necessarily blocked by a policy. *(Manual pp. 174.)*
* **Restore:** Operation to unblock a blocked user. Not restoration of deleted user data. *(Manual pp. 299.)*
* **SI User:** Smart Identification User enrolled for smart-card access at other branches without local enrollment there. Manual also uses Special Identification User; retain SI User as canonical label. *(Manual pp. 310.)*
* **Special Card:** RFID card encoded to execute a Special Function at a door. Not an ordinary user authentication card. *(Manual pp. 308.)*


### Access Permissions & Scheduling

* **Access Group:** Group of users sharing access privileges, with access levels configured for working, break and non-working periods. Not a collection of doors. *(Manual pp. 291.)*
* **Functional Group:** User grouping used to determine eligibility for Special Functions. Default groups Admin, Staff, Visitor; not management accounts. *(Manual pp. 154, 296.)*
* **Access Level:** Configured level used in comparing user privileges with zone requirements. Not Access Mode or route level. *(Manual pp. 174, 291.)*
* **Access Mode:** Configured credential requirement for access at an applicable reader or zone. Not Panel Mode. *(Manual pp. 172–175.)*
* **Access Rule:** Conditional rule for access to doors during a specified time duration, assignable to users. Not the generic term business rule. *(Manual pp. 355.)*
* **Time Zone (Access Policy):** Configured time interval used for access permissions. Distinguish from geographic Time Zone in date/time settings; UI label remains Time Zone. *(Manual pp. 337.)*
* **Time Zone (Date and Time):** Geographic time setting used for system date and time. Not Access Policies > Time Zone. *(Manual pp. 29, 204.)*
* **Shift:** Defined period of official working hours. Not a Schedule. *(Manual pp. 362.)*
* **Schedule:** Combination of shifts representing working and non-working periods. Access Schedule context; not a Time Trigger. *(Manual pp. 362.)*
* **Holiday Schedule:** Named collection of configured holidays. Not a shift or time zone. *(Manual pp. 370.)*


### Advanced Access Control

* **Anti-Pass Back (APB):** Policy enforcing credential entry/exit sequencing. Local applies at zone level; Global across zones at panel level. *(Manual pp. 176–177.)*
* **Hard APB:** APB restriction that denies access on the documented sequence violation. Not Soft APB. *(Manual pp. 176.)*
* **Soft APB:** APB restriction that permits access while generating a violation event and warning. Not Hard APB. *(Manual pp. 176.)*
* **Forgiveness:** Configured reset of APB status. Day change or timer expiry; not user restoration. *(Manual pp. 176–177.)*
* **2-Person Rule:** Policy requiring valid credentials from two users to grant access to a zone. Not two credentials belonging to one user. *(Manual pp. 318.)*
* **Primary Must:** 2-Person Rule mode requiring at least one Primary Group member. Distinct from Primary and Secondary Must. *(Manual pp. 176.)*
* **Primary and Secondary Must:** 2-Person Rule mode requiring one member of each group. Not Primary Must. *(Manual pp. 176.)*
* **First-IN User Rule:** Policy requiring an eligible First-IN User to activate access for others for the applicable period. VIP access alone does not activate the zone for others. *(Manual pp. 328.)*
* **Access Route:** Policy defining permitted doors and levels in a sequential or non-sequential route. Not Door Group. *(Manual pp. 322.)*
* **Smart Card Access Route:** Predefined sequential route using specified doors and levels in the smart-card context. Not interchangeable with Access Route. *(Manual pp. 332.)*
* **Access Cluster:** Grouping of doors used to allow or restrict access between clusters. Not Access Zone or Door Group. *(Manual pp. 343–346.)*
* **Occupancy Control:** Policy monitoring or controlling the number of users within a zone. May monitor one zone to control another. *(Manual pp. 347.)*
* **Monitor Zone:** Zone whose occupancy is evaluated by Occupancy Control. Not necessarily the Control Zone. *(Manual pp. 347.)*
* **Control Zone:** Zone whose access is controlled by an Occupancy Control rule. Not necessarily the Monitor Zone. *(Manual pp. 347.)*
* **Dead Man Zone:** Safety feature requiring a user in a risky zone to exit at configured intervals to reset the alarm. Not DND Zone. *(Manual pp. 149.)*
* **DND Zone:** Do Not Disturb zone feature restricting access for a period. Not Dead Man Zone. *(Manual pp. 177.)*
* **Duress Detection:** Feature allowing a user to notify security when access is forced under threat. Not a generic access denial. *(Manual pp. 150.)*
* **Absentee Rule:** Policy blocking users after a configured period of credential non-use. Not an attendance absence calculation. *(Manual pp. 147.)*
* **Man Trap Door Group:** Configured group of doors used for Man Trap access control. Not ordinary Door Group. *(Manual pp. 183–187.)*
* **Multi-Level Access:** Feature allowing a user to access multiple assigned doors using a single credential presentation. MLAT context; not Access Level. *(Manual pp. 383.)*
* **Rack:** Door grouping in Multi-Level Access configuration. Not a generic Door Group. *(Manual pp. 383.)*
* **Special Function:** Predefined operation performed from a door, including access, attendance or administrative operations. Eligibility may depend on Functional Group. *(Manual pp. 154.)*
* **Global Special Function:** Special Function applicable across doors irrespective of zones. Global Lock, Global Unlock, Global Normal, Global Arm, Global Disarm; check SDK support. *(Manual pp. 9, 154.)*


### Elevator Access

* **Elevator Access Control (EAC):** Feature controlling user access to elevator floors. Not Smart Elevator Access Control. *(Manual pp. 395.)*
* **Elevator Floor Group:** Configured grouping of accessible floors across elevators. Not Smart Elevator Floor Group. *(Manual pp. 395–401.)*
* **Smart Elevator Access Control:** Elevator access feature in the destination control system context. Check supported door types and SDK. *(Manual pp. 409.)*
* **Destination Control System (DCS):** Elevator system coordinating destination-based elevator operation. Not conventional EAC. *(Manual pp. 409.)*
* **Elevator Facility:** Configured entity containing doors and floors in Smart Elevator Access Control. Not an individual elevator by default. *(Manual pp. 412.)*
* **Smart Elevator Floor Group:** Configured grouping of accessible floors across Elevator Facilities. Not Elevator Floor Group. *(Manual pp. 418.)*

---

## 3. Hardware & Door Control Terms

* **Door:** Panel Door, including supported variants, configured and managed by PANEL200. Manual uses Door for Panel Door; distinguish logical Door from physical door leaf when necessary. *(Manual pp. 3, 218.)*
* **Door ID:** Identifier of a configured Door. Not necessarily hardware serial number. *(Manual pp. 218.)*
* **Door Type:** Configured type of connected Door. Do not infer reader or protocol compatibility solely from this term. *(Manual pp. 218.)*
* **Reader:** Device or interface used to obtain credentials for access. Entry Reader and Exit Reader indicate access direction. *(Manual pp. 6, 176, 218–235.)*
* **Reader Group:** Reader configuration grouping used in applicable door/controller variants. Not Door Group under Devices. *(Manual pp. 235–236.)*
* **Exit Switch:** Input used for exit operation. Not an Exit Reader; does not inherently identify a user. *(Manual pp. 6, 235.)*
* **Door Sense:** Input indicating physical door state. Not the lock state; required for documented Auto Re-lock behavior. *(Manual pp. 236.)*
* **Auto Re-lock:** Feature that re-locks a door after it closes following normal opening, subject to applicable configuration. Distinguish from Pulse Timer. *(Manual pp. 236.)*
* **Degraded Mode:** Configured access behavior when a door loses communication with PANEL200. Basic and Advanced types; not a synonym for every offline state. *(Manual pp. 174.)*
* **Access Zone:** Defined security area containing one or more doors, used to apply access policies. Zone; not Door Group or Access Cluster. *(Manual pp. 172.)*
* **Door Group:** Collection of doors assigned to users for selective access; a door can belong to multiple groups. Not Access Group, Access Zone or hardware-specific Door Group label. *(Manual pp. 248.)*

### Communication Interfaces & Card Data

* **RS-485:** Communication interface used in supported device connections. Not Ethernet or an application protocol; distinguish panel-to-door from controller-to-reader link. *(Manual pp. 15, 218, 232–235.)*
* **Ethernet:** Network communication interface for connecting supported devices. Not RS-485. *(Manual pp. 15, 218.)*
* **OSDP:** Open Supervised Device Protocol used in supported reader communication configurations. Expansion is standard industry terminology; verify device, interface and SDK applicability; not RS-485 itself. *(Manual pp. 10, 232–235, 481.)*
* **PD:** Peripheral Device in OSDP terminology. Not a Panel Door by definition. *(Manual pp. 481.)*
* **CP:** Control Panel in OSDP terminology. Do not automatically equate protocol role with COSEC PANEL200 hardware. *(Manual pp. 481.)*
* **ACU:** Access Control Unit in OSDP terminology. Protocol role; verify actual controller. *(Manual pp. 481.)*
* **SCS:** Secure Channel Session in OSDP terminology. Not SCBK. *(Manual pp. 481.)*
* **SCBK:** Secure Channel Base Key. Not a session key. *(Manual pp. 481.)*
* **Card Format:** Programmable structure of card number data used for identification. Not Card Personalization or Wiegand Out Format. *(Manual pp. 262.)*
* **Card Personalization:** Configuration of smart-card memory fields and mapping. Not Card Format. *(Manual pp. 267.)*
* **Wiegand Out Format:** Configured output data structure for Wiegand output. Not input Card Format; earlier SDK naming may differ. *(Manual pp. 272, 12.)*
* **NTP:** Network Time Protocol used for synchronizing date and time. Expansion is standard terminology; not an access schedule. *(Manual pp. 29–30.)*

### Automation, Monitoring & Alarms

* **Auxiliary Input:** Input port used for external signals such as sensors. AUX I/P. *(Manual pp. 15.)*
* **Auxiliary Output:** Output port used to activate external equipment or annunciation. AUX O/P. *(Manual pp. 15.)*
* **Input Group:** Configured grouping of inputs for I/O processing. Not a user group. *(Manual pp. 160–168.)*
* **Output Group:** Configured grouping of outputs or actions for I/O processing. Not Input Group. *(Manual pp. 160–168.)*
* **IO Link:** Configuration linking an Input Group with an Output Group. IO Linking; not a physical network link. *(Manual pp. 168.)*
* **Time Trigger:** Scheduled activation of configured actions at a specified time. Time Triggered schedule; not Access Schedule. *(Manual pp. 169–171.)*
* **Event:** Recorded occurrence related to access, doors, alarms or system operation. Not necessarily an alarm or notification. *(Manual pp. 107, 114.)*
* **Live Events:** Automatically updated view of events as they occur. Not historical Event Logs. *(Manual pp. 107.)*
* **Event Logs:** Historical records of occurred events and their details. Not System Logs. *(Manual pp. 114.)*
* **Alarm:** Indication generated for a configured alarm condition. Not every Event is an Alarm. *(Manual pp. 141–142.)*
* **Alert:** Configured SMS or email notification associated with an event. Not synonymous with Alarm. *(Manual pp. 444.)*
* **System Logs:** Diagnostic/debug information for troubleshooting. Not Event Logs or a guaranteed audit trail. *(Manual pp. 479.)*

---

## 4. Storage, Persistence & Offline Behavior

* **SD Card:** Storage for internal processing data (p. 16).
* **Storage Details:** Displays internal and external storage type, free space and total space (p. 475).
* **Device Storage Alert:** External storage usage of 90% or above triggers the alert when configured (p. 475).
* **Captured Snapshot Details:** Count of configured user-event snapshots; snapshots can be deleted and are automatically deleted on panel mode change or System/Factory Default (pp. 475–476).
* **Degraded Mode:** Configured door behavior when communication with PANEL200 is lost; not a general server-offline policy (p. 174).
* **Time Synchronization:** PANEL200 supports automatic NTP synchronization and manually configured date/time (pp. 29–30, 204).
* **Not established:** Atomic flash writes, queue ordering, retry/ACK semantics, overwrite rules, UTC persistence and latency targets require verified engineering contracts.

---

## 5. Security & Compliance Baselines

* **Authentication Type:** Basic or Digest for applicable HTTP/HTTPS API access; manual recommends Digest (p. 130).
* **Authentication Algorithm:** Digest supports MD5 or SHA-256 in the documented configuration (p. 131); this is a description of existing options, not a recommendation to use MD5.
* **Web Server Encryption:** Configurable secure HTTPS access to panel webpages and APIs (p. 131).
* **TCP Server Encryption:** Applicable only in COSEC-Server Mode (p. 131).
* **Password Policy:** Management account password configuration rules (p. 462).
* **SDK applicability:** SDK1 lacks selected features, including documented authentication configuration options; Third Party-Server Mode requires SDK2 (pp. 5, 9–12).
* **Not established:** Mandatory TLS versions, hashing/storage implementation, immutable audit records, STQC applicability and compliance guarantees require approved security baselines.

---

## 6. Standard UI & API Conventions

* **Header Bar:** Top-level navigation and actions; available icons vary by page (p. 24).
* **Collapsible Panel:** Left-side configuration navigation (pp. 25–26).
* **Setup Wizard:** Standalone Mode configuration flow; changes are reflected in corresponding configuration pages (pp. 23, 27–28).
* **Save / Cancel:** Save commits configured changes; Cancel discards changes on applicable pages. Wizard navigation has distinct behavior (p. 28).
* **Dashboard View / Dashboard Actions:** Viewing and performing commands are distinct permissions (pp. 455–461).

---

**Review boundary:** This is a reformatted product glossary, not an approved firmware/API contract. The supplied example defines illustrative implementation rules; those have not been imported as PANEL200 requirements. PM and engineering review is required before approval.
