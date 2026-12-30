# FR / NFR ANNOTATION GUIDELINE

---

## 1. THREE MANDATORY GOLDEN RULES

1. **ANNOTATE TO THE DEEPEST LEVEL YOU ARE CERTAIN OF:** Select a level-3 leaf code if sufficiently certain (e.g., `1.1.1` or `2.1.1`). If not certain at a deeper level, you are allowed to stop at a level-1 or level-2 parent code (e.g., `1`, `1.1`); choosing a leaf code is not mandatory.
2. **A LABEL MUST HAVE EVIDENCE:** Record concise words or phrases sufficient to demonstrate the basis for annotation from the sentence content; continuous verbatim quoting is not required. Do not infer "surely the system must have this feature".
3. **MULTI-LABEL WHEN THERE ARE MULTIPLE OBLIGATIONS:** A sentence can carry multiple labels (both FR and NFR), separated by commas (e.g., `1.2.2,2.1.1`).

* **Quick distinction between FR vs NFR:**
  - **FR (What does the system do?):** Behavior, features, data processing, user interfaces, storage, sending/receiving.
  - **NFR (What are the qualities/constraints?):** Fast/slow (time), security, fault tolerance, learnability, RAM capacity, compatibility.

* **Special cases:**
  - **Not a requirement** (introductory sentences, comments, headings): enter `0`.
  - **Too ambiguous / Incomprehensible:** enter `0`.

---

## 2. 3-STEP PROCESS FOR ANNOTATING A SENTENCE

```
[Step 1: Read original sentence] ──> [Step 2: Look up 48-label Tree] ──> [Step 3: Record results in Excel file]
      (Underline keywords)              (Apply distinction table)                  (id, text, label, evidence)
```

1. **Step 1 (Read & Underline):** Read the verbatim sentence, identify action clauses or quality criteria.
2. **Step 2 (Look up & Select leaf code):** Refer to the tables in Section 3 and Section 4 below to select the most appropriate leaf code.
3. **Step 3 (Record results):** Keep `id` and `text` unchanged. The annotator enters the label code into `label` and the concise words/phrases as evidence into `evidence`.

---

## 3. 48 LEAF LABELS QUICK REFERENCE TABLE (CHEATSHEET)

### A. FR Branch: Functional Requirements (20 leaf labels)

| Leaf Code | Label Name | Brief Meaning | Indicators / Recognition Keywords |
| :---: | :--- | :--- | :--- |
| **1.1.1** | Input validation | Input data validation | Format, positive number, required field, regex, string length |
| **1.1.2** | Operational sequencing | Business operational sequencing | Must perform step A *before* step B; prerequisites |
| **1.1.3** | Error handling | Handling when an error occurs | When error occurs: abort processing, display error code, retry |
| **1.1.4** | Parameter effects | Behavior changes according to configuration | Enabling/disabling config flag (flag, parameter) alters outcome |
| **1.1.5** | Input–output computation | Calculation / output transformation | Calculate total amount, tax formula, currency conversion, filter results |
| **1.2.1** | System interfaces | Major system interfaces | Communication with ERP systems, Core Banking, payment gateways |
| **1.2.2** | User interfaces | User interface interactions | Display screens, buttons, data tables, menu bar, forms |
| **1.2.3** | Hardware interfaces | Hardware device interfaces | Barcode scanners, receipt printers, sensors, GPS |
| **1.2.4** | Software interfaces | Software interfaces / Libraries | Calling REST APIs, third-party SDK libraries, web services |
| **1.2.5** | Communication interfaces | Network communication protocols | Sending/receiving via HTTP/HTTPS, MQTT, TCP/IP, WebSocket |
| **1.3.1** | System operations | General system operations | System startup, shutdown, scheduled automated tasks (cron jobs) |
| **1.3.2** | Modes and states | System modes and states | Maintenance mode, offline mode, standby/idle state |
| **1.4.1** | Information management | General information management | Archiving records, logging audit trails, backup, exporting reports |
| **1.4.2** | Database management | In-depth database management | Foreign key constraints, SQL statements, indexes, ACID transactions |
| **1.5.1** | Verification methods | Verification / acceptance testing methods | Requirements must be verified via load testing, field inspection |
| **1.5.2** | Verification traceability | Requirements traceability | Requirements must be linked to test cases and acceptance results |
| **1.6.1** | Deployment | Operational deployment | Release process, deployment to staging/production servers |
| **1.6.2** | Sustainment support | Documentation & lifecycle support | Providing user manuals, maintenance documentation for administrators |
| **1.6.3** | Packaging & transportation | Packaging and transportation | Packaging installation discs, crating equipment for handover |
| **1.6.4** | Retirement | System retirement / Decommissioning | Process for shutting down legacy systems, data disposal or migration |

---

### B. NFR Branch: Non-Functional Requirements (28 leaf labels)

| Leaf Code | Label Name | Brief Meaning | Indicators / Recognition Keywords |
| :---: | :--- | :--- | :--- |
| **2.1.1** | Time behavior | Processing time / Execution cycle | Response within X seconds/milliseconds, cycle every 60 seconds |
| **2.1.2** | Resource utilization | Resource utilization level | Max 500 MB RAM usage, occupy under 10% CPU, disk storage |
| **2.1.3** | Capacity | Maximum capacity | Handle 10,000 concurrent users, store 1 million records |
| **2.2.1** | Co-existence | Coexistence in shared environment | Co-run on the same server with other applications without conflicts |
| **2.2.2** | Interoperability | Data interoperability capability | Partner systems directly read and understand data without modification |
| **2.3.1** | Appropriateness recognizability | Appropriateness recognizability | Users immediately recognize what the software is used for upon opening |
| **2.3.2** | Learnability | Ease of learning | New users can operate independently after 15 minutes of reading documentation |
| **2.3.3** | Operability | Ease of operation / Control | Convenient operations, ability to cancel operations, customizable shortcuts |
| **2.3.4** | User error protection | Prevention of user accidental actions | Confirmation before deletion, disable Submit button when data is empty |
| **2.3.5** | UI aesthetics | Interface aesthetics | Harmonious blue–white palette, pleasing font, standard layout |
| **2.3.6** | Accessibility | Accessibility for people with disabilities | Screen reader support for visually impaired, large fonts |
| **2.4.1** | Maturity | Operational stability / Maturity | Failure rate under 1 time/month under normal operating conditions |
| **2.4.2** | Availability | Operational availability | 99.9% uptime, system operational 24/7 |
| **2.4.3** | Fault tolerance | Fault tolerance capability | System continues running normally even if one server crashes |
| **2.4.4** | Recoverability | Recoverability after incidents | Restore data state within 30 minutes after a crash |
| **2.5.1** | Confidentiality | Confidentiality / Read authorization | Only authorized persons can view, encryption of sensitive data |
| **2.5.2** | Integrity | Security integrity | Prevent and detect unauthorized data modifications (tampering) |
| **2.5.3** | Non-repudiation | Non-repudiation | Digital signatures, legal evidence confirming sender cannot deny |
| **2.5.4** | Accountability | Action accountability | Trace each action to a specific account (who did what and when) |
| **2.5.5** | Authenticity | Identity authenticity | Account/password login, two-factor authentication (2FA), OTP |
| **2.6.1** | Modularity | Modularity | Design independent modules; modifying module A does not affect module B |
| **2.6.2** | Reusability | Source code reusability | Modules can be reused for other software projects |
| **2.6.3** | Analysability | Analysability / Ease of diagnostics | System outputs detailed logs helping developers diagnose root causes |
| **2.6.4** | Modifiability | Ease of modification / Upgradability | Add new features without degrading current quality |
| **2.6.5** | Testability | Ease of automated testing | Provide mock APIs, mock data for automated unit test execution |
| **2.7.1** | Adaptability | Environmental adaptability | Runs smoothly on Windows, Linux, and macOS |
| **2.7.2** | Installability | Ease of installation / Uninstallation | Complete software installation in 3 steps, under 5 minutes |
| **2.7.3** | Replaceability | Replaceability | Can serve as a complete replacement for legacy software of the same type |

---
