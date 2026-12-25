# P024 — Pawsfect public inquiry handoff

## Purpose

The public waitlist must open a user-controlled email draft to a reviewed recipient without storing, transmitting or claiming receipt of the visitor's information. This gate inspects the fixed public root and one same-origin JavaScript module. It never sends email, opens an inbox, changes DNS or confirms a booking.

## Observation — October 24, 2026

The live site used `hello@pawsfectwalks.com` for waitlist, partnership, general contact and policy paths. Credential-free Cloudflare DNS-over-HTTPS lookups returned no MX answer for `pawsfectwalks.com`, no root TXT answer and NXDOMAIN for `_dmarc.pawsfectwalks.com`. Those public observations do not establish a functioning mailbox. The canonical portfolio configuration already names `jordan.robison@gmail.com` as the approved public Pawsfect inquiry recipient.

P024 replaces only the native site's recipient text and mailto targets with the already-public approved address. It preserves the visual design, exact waitlist subject, user-initiated email-app behavior, no-storage statement and warning against addresses, access codes, payment details, IDs and medical records.

## Verification boundary

- exact fixed HTTPS root and validated same-origin hashed module;
- only the approved recipient in public mailto routes;
- the placeholder `john@example.com` remains permitted only as the visible email-field example;
- exact waitlist/partnership subjects and privacy/no-storage language;
- no unconfigured alias, form service, background request, browser storage, checkout or booking-confirmation marker;
- PR checks use offline fixtures only; scheduled/manual trusted-main checks perform two bounded credential-free GETs.

## Completion evidence — October 24, 2026

Native [PR #7](https://github.com/jordanistan/PawfectWalks/pull/7) merged as `ea5e02497e9b5d846be3e19e6ab18b68970114e3` after [Action run 40140603830](https://github.com/jordanistan/PawfectWalks/actions/runs/40140603830) passed. After the existing host deployed the change, both bounded public audits passed against root size 1,039 bytes and bundle size 173,376 bytes with SHA-256 `ccf7f50dbcc690e8da20170669b7ef199e81fe240c81729e36623f41fb5c6e7e`.

This proves the reviewed public routes and disclosures are present. It does not prove that a message reaches the inbox.

## Owner-only inbox acceptance

Status: **pending** until Jordan personally verifies both receipt and reply. The public audit checks the site's routing and disclosure, not mail delivery.

1. On GitHub Actions, manually run **Pawsfect inquiry handoff audit** on `main`. Check that both `validate` and `live` pass. Stop on a failure and review the public route before sending anything.
2. Open the live Pawsfect Walks site and use its public waitlist contact flow to open a draft from a **separate mailbox you control**. Confirm the draft targets the approved public inbox. Replace the body with plain text: “Owner delivery test only. No booking requested.” Use only synthetic input if the page requires fields. Do not add attachments, signatures with personal details, or real customer, pet, address, access, payment, identity, or medical information.
3. Send exactly one test message yourself. Open the approved inbox and confirm it received the test in the expected folder, without relying on the sender's Sent folder or a site confirmation. Reply once from the approved inbox to the controlled sender with “Owner reply test only.” Confirm the reply reaches that sender.
4. Mark **pass** only if the deployed draft targets the approved inbox and both legs arrive as expected. Mark **fail** if there is a wrong recipient, bounce, unexpected forwarding, spam-only delivery, or a missing reply; leave the gate pending and investigate privately. If an owner account is inaccessible or either leg cannot be checked, leave it **pending**, not passed. Retest after an approved recipient, mail-routing, or hosting change.

After a completed check, post only the date, reviewed source commit and neutral pass/fail in [P003](https://github.com/jordanistan/illnetwork/issues/29). Do not post screenshots, message contents, headers, account details or private evidence. A suitable record format is `Inbox acceptance: <date> | <reviewed source SHA> | <pass/fail>`.

P003's seven operating confirmations and P015's eight recruiting gates remain pending. A working email route does not authorize bookings, recruiting, dispatch, paid care or revenue.
