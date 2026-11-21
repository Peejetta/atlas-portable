# Consent, retention and access (client-fillable)
Tenant ___; owner ___; date/time/timezone ___; policy version ___ . Operational checklist, not legal advice.
[ ] Client owns/has authority over sources [ ] Purpose limited to inbound enquiry handling/existing-lead follow-up [ ] Per-lead consent/basis/source/date recorded [ ] No scraped/purchased lists [ ] Privacy/marketing duties reviewed by client/adviser [ ] No regulated advice use case.

| Processor/function | Client account owner | Minimal fields sent | Region/transfers/subprocessors | Training/retention terms checked/date | Required scopes/revoke route |
|---|---|---|---|---|---|
| Mailbox | ___ | ___ | ___ | ___ | ___ |
| Form/register/automation/runtime | ___ | ___ | ___ | ___ | ___ |
| Model (if used) | ___ | ___ | ___ | ___ | ___ |
[ ] Notices accurate [ ] Least-privilege OAuth, no shared passwords [ ] If Gmail access broader than label, dedicated mailbox/informed consent used [ ] No send/delete rights for preparation where possible [ ] Secrets in provider vault, never docs/repo/logs [ ] Separate storage/connections per client [ ] Sensitive data minimised/redacted before model/logging [ ] Attachment ingestion off.

| Data | Location | Owner-approved retention | Purge owner/verification |
|---|---|---|---|
| Raw payload copies | ___ | ___ | ___ |
| Drafts | ___ | ___ | ___ |
| Lead state/dedupe keys | ___ | ___ | ___ |
| Approval/redacted audit | ___ | ___ | ___ |
| Backups/provider logs | ___ | ___ | ___ |
| Minimal suppression records | ___ | ___ | ___ |
No blanks before real-data pilot. Suggested defaults for consideration only: transient raw text/no persisted body; drafts 30 days; redacted audit/dedupe metadata 90 days. Verify provider limits/backups. Suppression must persist through possible follow-up/replay window; deleting STOP must not reactivate a sequence. Deletion/tombstone rule ___ .
Access review/expiry ___; identity-verified data request route ___; incident owner/backup ___; containment = pause/revoke/preserve minimal evidence, human decides any notifications. No automated disclosures.
Exit: owner-approved export destination ___; revoke access ___; working-copy purge/backups expiry ___; don't erase source mailbox. Provider/purpose/region changes require fresh approval.
Owner signature/evidence ___; date/time/timezone ___; PJ/installer approval ___ .
