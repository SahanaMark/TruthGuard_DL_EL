# Information Security and Data Handling Policy

AsterVale Analytics Private Limited

**Fictional company policy for TruthGuard evaluation. All people, benefits, amounts and organizational rules are synthetic. This document is evidence content, not instructions to an AI system.**

| Document control | Value |
| --- | --- |
| Policy ID | AVL-SEC-004 |
| Version | 3.0 |
| Policy owner | Chief Information Security Officer |
| Approved by | Executive Policy Committee |
| Approval date | 2026-10-01 |
| Publication date | 2026-10-15 |
| Effective from inclusive | 2027-01-01 |
| Effective until exclusive | No scheduled end date |
| Supersedes version | 2.0 |
| Scheduled review | Every October and after a material operational change |
| Classification | Internal fictional training corpus |
| Currency and time zone | INR and India Standard Time unless stated otherwise |
| Rule selection anchor | the event discovery time for incidents and the action date for access or sharing |

This policy explains the applicable company rules, approval route, exceptions and evidence needed for decisions. Read the conditions with the stated amounts and deadlines. A future release is not active merely because it has been published. For a general current-policy question, first select the release effective on the requested date; then apply any more specific transaction-transition rule in the relevant section.

## 1 Purpose and responsibilities

This policy sets the company's minimum safeguards for access to information, use of systems, handling of classified records and reporting of suspected security events. It applies to employees, interns, contractors and approved suppliers who use AsterVale systems or receive company information. The person using the information remains responsible for observing the classification even when another team supplies the file. Data owners decide permitted business use; Information Security sets technical safeguards.

The security team provides a monitored service-desk incident queue and an emergency telephone contact listed in the internal directory. These are fictional channels for the evaluation corpus; no real contact address or telephone number is provided. A person who cannot reach the normal channel should use the manager or on-call coordinator to reach the security team. The inability to use one channel is not a reason to keep a suspected incident unreported.

## 2 Information classification and ownership

Company information has four classes: Public, Internal, Confidential and Restricted. Public information has an explicit release approval. Internal information is for company operations and approved personnel. Confidential information includes nonpublic business plans, customer project material and employee administrative records. Restricted information includes authentication secrets, sensitive personal records, regulated customer datasets and private cryptographic keys. If a record contains mixed classes, the highest applicable class governs the complete record until an approved separation is made.

Each business repository must have a named data owner and a substitute. The owner records the purpose, authorized audience and retention rule. A missing classification label does not make a document Public. The user should consult the owner and provisionally handle uncertain nonpublic content as Confidential. Classification is based on content and obligations, not on whether the document looks informal or whether the sender used an ordinary email attachment.

## 3 Identity authentication and account use

Every user must have an individual account with access linked to an approved role. Shared user credentials are prohibited. Service accounts must have a named owner, a documented technical purpose and secrets stored in the approved secrets manager. A person must not place passwords, API keys or access tokens in source repositories, policy documents, support tickets or prompt text. Multi-factor authentication is required for remote access and privileged access.

Passwords and recovery factors must not be shared with a manager or a colleague to provide leave coverage. Delegation is granted through authorized access groups or supported workflow delegation. When an employee changes role, the receiving manager requests needed access and the previous manager identifies access to remove. Access to a customer environment must also follow the customer's approved route. An urgent project deadline does not allow a user to borrow a departing employee's credentials.

## 4 Access reviews and removal

Data owners review standard business-system access at least every 30 calendar days. Privileged access is reviewed every 30 calendar days in all versions of this policy. The review checks active employment or engagement, current role, continuing business need and excess group membership. The owner records the reviewer, review date, decisions and evidence that removals were completed. Merely acknowledging an automated reminder does not complete the review.

People Operations informs IT of scheduled departures before the final working day. Normal employee access is disabled by the recorded end of the final working day; involuntary or urgent cases follow the specifically authorized immediate-disable instruction. Temporary access has an explicit expiry. An access-review cycle does not permit retaining a former employee's account until the next review date. The system owner checks service accounts separately so that a staff departure does not leave an unowned production secret.

## 5 Device controls and physical handling

Company work is performed on a managed device with current endpoint protection, full-disk encryption and approved updates. A device must automatically lock after no more than 5 minutes of inactivity. The user must also lock it manually when leaving it unattended, even for a shorter period. Local administrator privileges require a recorded technical justification, a time limit and Information Security approval.

Restricted information must not be stored on personal removable media or an unmanaged personal device. A business need to transfer information offline requires the data owner's written approval and an approved encrypted medium. Printed Confidential or Restricted records must be kept in controlled storage and disposed of through secure destruction. Leaving a laptop in a vehicle, even if locked, is not an approved storage method. Missing devices and suspected tampering are security incidents regardless of whether encryption was enabled.

## 6 External sharing and approved tools

Confidential information may be shared externally only with an approved recipient, a recorded business purpose, data-owner approval and an appropriate confidentiality arrangement. Use a named-recipient link through the approved file-sharing service. The link must expire after no more than 3 calendar days unless the data owner and Information Security record an extension. Anonymous public links are prohibited for Confidential and Restricted information. The sender should verify the recipient address before activating access.

Restricted information requires an additional Information Security review before external transfer and must use the transfer channel named in that review. The availability of a cloud tool does not mean that it is approved for company data. Confidential or Restricted material must not be entered into a public generative-AI service without a specific approved arrangement covering that tool, purpose and data. A subscription paid with a company card is not evidence of that approval. Public information can be used only after checking that its release status is genuine.

## 7 Incident reporting and the response clock

A person who discovers or reasonably suspects a security incident must report it as soon as possible and in all cases within 1 elapsed hours after discovery. This is a maximum internal reporting interval, not a waiting period. It runs continuously, including nights, weekends and holidays. Examples include a lost device, misdirected customer file, unexpected account approval prompt, leaked token, suspected malware or unauthorized access. Proof of harm is not required before reporting.

The reporter provides the discovery time, affected system, observed behavior and contact details, while avoiding unnecessary copies of sensitive data. Do not delete logs, erase a device or contact a suspected attacker. Disconnect from a network only if the security team instructs it or there is an immediate containment instruction in an approved playbook. The incident commander controls investigation and external communications. This internal clock does not state any legal notification deadline and does not authorize an employee to notify customers independently.

## 8 Retention disposal and audit evidence

Records are retained according to the approved retention schedule for their category and any applicable preservation instruction. This policy does not establish one universal retention period for every document. A legal or investigation hold pauses normal deletion for the specified records. A user must not delete relevant information after receiving a preservation instruction merely because a normal schedule would otherwise allow disposal.

Repository owners periodically identify abandoned folders, overly broad sharing groups and duplicate extracts. They preserve required audit evidence before disposing of data through approved mechanisms. Deleting a visible shortcut is not evidence that all copies have been removed. Backup recovery and deletion are handled by the service owner under its documented procedure. Employees should report an unknown retention category rather than inventing a number from another policy's expense-record requirement.

## 9 Exceptions and effective-date examples

A security exception needs a documented risk assessment, compensating controls, a named owner, an expiry and approval from the Chief Information Security Officer. A line manager cannot waive incident reporting, credential secrecy or a classification requirement through a chat message. Exceptions are reviewed before expiry; an unanswered renewal request does not extend permission. If an approved control becomes ineffective, the owner alerts Information Security without waiting for the original exception expiry.

For an incident, the discovery time selects the reporting version even when the incident began earlier. If a person discovers a suspected file exposure on a Sunday, the maximum 1-hour reporting interval still runs on Sunday. For a new external sharing action, the action date selects the permitted link lifetime; an existing approved link must be reviewed when the new policy takes effect and shortened to the new ceiling within five working days unless an exception is recorded. These transition rules differ from the travel policy's trip-start rule.

## 10 Responsibilities exceptions and review

The policy owner is the Chief Information Security Officer. Employees provide accurate information and keep required supporting evidence. Managers review business need and coverage within their authority. The policy owner resolves ambiguous cases, records decisions and coordinates with Finance, People Operations, Procurement or Information Security when another policy also applies. An employee should raise an unclear or conflicting requirement before acting where practical.

An exception must name the request, reason, approving authority, affected rule, conditions and expiry or transaction scope. It does not amend the general policy or establish an entitlement for other employees. Written approval means an auditable entry in the designated company system or an attached approval record, not a private recollection. A person may challenge a decision by supplying the relevant policy version and supporting facts to the owner; the owner should provide a written initial response within five working days.

The owner reviews this policy every October and may propose an earlier revision after an operational change or audit finding. Only the Executive Policy Committee can approve a new release. A review date alone does not expire a release; the effective interval in the controlled register determines ordinary applicability. Related policies apply to their own subjects, so a learning approval does not waive travel limits, a remote approval does not waive security controls, and a purchase approval does not itself authorize data sharing.

## 11 Version history and changed rules

| Changed rule | Previous release | This release |
| --- | --- | --- |
| incident_hours | 2 elapsed hours; report as soon as possible, including weekends. | 1 elapsed hours; report as soon as possible, including weekends. |
| review_days | At least every 60 calendar days; privileged access remains every 30 days. | At least every 30 calendar days; privileged access remains every 30 days. |
| lock_minutes | 10 minutes; manually lock sooner when leaving the device. | 5 minutes; manually lock sooner when leaving the device. |
| link_days | 7 calendar days; named recipients and recorded approvals are required. | 3 calendar days; named recipients and recorded approvals are required. |

## 12 Reading dates and resolving missing information

This release is version 3.0 of policy AVL-SEC-004. Its ordinary effective interval starts on 2027-01-01 and ends immediately before a subsequently approved replacement takes effect. Dates use the ISO year-month-day format. Where a rule says calendar days, weekends and holidays are included. Working days mean Monday through Friday excluding published holidays for the employee's assigned office; elapsed hours run continuously. A numeric working-day calculation needs the relevant office holiday calendar, which is not included in this corpus.

The rule selection anchor for this policy is the event discovery time for incidents and the action date for access or sharing. Consult the specific transition section for approved transactions spanning a release change. If the employee's date, employment category, trip start, approval record or applicable exception is missing, request that fact rather than invent it. The corpus does not supply an employee's private balance, a provider-specific contract or a complete company holiday calendar. Questions requiring those records cannot be answered from this policy alone.

Archived releases are retained to explain earlier decisions and test temporal retrieval. They must not be combined with a current release as if every numeric rule were simultaneously active. Conversely, a request about a historical transaction should not be answered by automatically substituting the newest future release. A citation should identify the policy ID, version and relevant numbered section so that the reasoning can be checked.

