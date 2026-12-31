# ILL Network — open-source to offer playbook
**Working draft • 2026-12-30. Not a commercial launch or a guarantee of revenue.**

## The three repositories

Ranked by ability to sell and deliver a narrow service, not by stars alone. Star counts are approximate public GitHub snapshots checked December 30, 2026; refresh before quoting. Stars signal interest, not paying demand.

| Rank | Repository and license | Specific business service | Proposed validation price | Why / risk |
|---|---|---|---|---|
| 1 | [Trivy](https://github.com/aquasecurity/trivy), ~41.5k stars, Apache-2.0 | ILL AppSec: managed software supply-chain and release review for GitHub-based SaaS teams and development agencies without an AppSec hire | $499 setup + $999/mo | Direct alignment with Jordan's security experience; repeatable managed process; requires strict permission and evidence handling |
| 2 | [Docling](https://github.com/docling-project/docling), ~72.6k stars, MIT code (check each model license) | Document intake service for small commercial property management firms: extract lease packets and invoices to structured review queues, with human validation before updates | $750 setup + $350/mo for capped volume | Concrete back-office workload; variable document layouts, sensitive documents and model terms are key constraints |
| 3 | [Activepieces](https://github.com/activepieces/activepieces), ~26.2k stars, MIT core; enterprise features separately licensed | Quote-follow-up automation for independent home-service firms: approved CRM lead intake, draft follow-up and owner-reviewed booking handoff | $500 setup + $300/mo for one capped workflow | Recurring opportunity, higher integration/notification variance and commercial feature licensing |

Trivy is the first offer. Do not sell someone else's software as proprietary or imply affiliation. Fees cover implementation, integration, review, reporting and ongoing management. Preserve license and notice requirements for redistribution; confirm specific component/version/license and transitive terms before distributing anything. Trivy: [Apache license source](https://github.com/aquasecurity/trivy/blob/main/LICENSE). Activepieces: [license explanation](https://github.com/activepieces/activepieces/blob/main/docs/about/license.mdx). Docling: [project license and model caveat](https://github.com/docling-project/docling#license). Verify official release artifact provenance/checksums and advisories before use; no scanner binary is bundled or run in this change.

## Identity and buyer
- Parent: ILL Network (ill.network). First descriptive offering: **ILL AppSec**. Internal heritage: original SpaceGhostKilla work; keep its public research, downloads, old URLs and repository intact pending separate migration. Illnet Rx is retired from this customer-facing lineup, not deleted. No claim of trademark clearance, legal entity, or product release.
- Positioning: engineer-led release security without the overhead of a dedicated AppSec function.
- Initial niche: small SaaS developers and development agencies with active GitHub workflows, container images or dependency-managed applications, small engineering teams and no dedicated AppSec engineer.
- Buyer: CTO, founder, engineering lead, or agency owner. Trigger: release review is manual, findings accumulate, or a customer requests SBOM / vulnerability evidence.
- Disqualify: urgent incidents, offensive testing, direct production environments, confidential or regulated data, employer-linked conflicts, and compliance or certification requests.

## Offer and delivery
- One authorized repository plus one build workflow or image. Proposed setup fee $499; managed review $999/month. Additional assets and remediation implementation separately quoted. No checkout or binding promises until owner gates pass.
- Setup: scope/authorization, approved scan versions and evidence process, baseline report, advisory-only check proposal and agreed risk policy.
- Weekly: approved pipeline evidence review, deduplicated finding backlog, suggested fix priorities. Monthly: concise report and one scheduled 30-minute review.
- Out of scope: 24/7 SOC, emergency response, penetration tests, production credentials, secret-history scans, independent compliance assurance, auto-merge, security guarantees.
- Fulfillment: customer-controlled execution and artifacts, written authorization, least privilege, verified tooling and restricted evidence channel. Human review for applicability and evidence gaps; only customer authorizes blocking or changes. See existing appsec-pilot/SECURITY.md and P027 global readiness gates.
- Demo: `python3 appsec-pilot/demo.py` from repo root; fictional fixture only. The website directly shows the sample's 9 instances and 5 high/critical instances. No real scanner integration, scanning, or validated automated remediation yet.
- Success criteria: authorized runs reproducible, report matches evidence and documents limitations, clear owners/priority, zero unauthorized access. Measure time, errors and usefulness; not a promised reduction in vulnerabilities.

## Prospecting plan (not an acquired lead list)
Create a 20-company first list using public company sites and engineering hiring pages. Search:
- "SaaS" "GitHub Actions" "Docker" hiring engineering teams
- "software development agency" "DevOps" "GitHub" public site
- "B2B SaaS" "security" "software bill of materials" engineering blog
Filter for one visible qualifying signal, working official URL, relevant publicly designated business contact, clear contact/opt-out policy, no employer conflicts. Track company, source URL/date, buyer role, reason fit, stage, last contact, opt-out, next activity. Do not scrape private addresses, invent contacts, or use leaked data. No outreach has been sent.

## Three reusable ad creatives — draft, not launched
Creative 1 (founder): **Ship code. Not risk.** Shipping regularly without dedicated AppSec? Explore a focused, engineer-reviewed release-security pilot for one repository.
Creative 2 (engineering lead): **Your scanner found it. Now what?** Turn raw dependency and configuration findings into a prioritized backlog your engineers can work through. See a fictional sample report.
Creative 3 (agency): **Security review without a security department.** One scoped workflow, a documented baseline and recurring review. Discuss your next release.
CTA on verified production: "Discuss a pilot". Ads are also available as printable HTML layouts in ads.html. Do not run paid ads yet; first validate the offer with unpaid, approved direct conversations. No guaranteed security, affiliation, testimonials, claims of outcomes or fabricated results.

## Draft cold email sequence (do not send until authorized)
Subject: Release review at [Company]
Hi [first name] — I noticed [specific verified public signal]. I’m developing ILL AppSec for teams that ship frequently but don't have a dedicated AppSec engineer. The pilot covers a scoped GitHub/container workflow, a prioritized findings backlog, and a monthly review. Would a 15-minute conversation about your current release review be useful? Happy to show a fictional sample first. If it’s not relevant, just let me know and I won't follow up. — Jordan, ILL Network

Follow-up 1 (four business days; no reply and no opt-out): Hi [name], following up once on the release-review pilot. I can show the sample risk summary before we discuss scope. Is vulnerability triage a problem on your team, or is another release bottleneck more important?

Final follow-up (one week; no reply and no opt-out): Hi [name], closing the loop. If a scoped release-security review ever makes sense, I’m happy to share the sample. No further follow-ups from me. Thank you.

## Short sales call and demo
1. Ask permission for a 15-minute conversation. What do you ship, who manages security findings, where is the most costly friction, and what evidence do customers request?
2. Ask about tools, build ownership, current review process, who authorizes the asset, and whether any data is sensitive. Do not request credentials or repo access in discovery.
3. Show synthetic sample report, explain the hypothetical HOLD and why human review matters. Clearly say the demo is not a live scan.
4. Scope one repository/workflow, explain setup and monthly price hypothesis, limitations and readiness. Ask whether scope and price are worth exploring, not for payment.
5. If qualified: written opt-in, owner verification, reviewed quote/terms, authorization and secure channel before execution.
6. Objection "Trivy is free": yes — fee is for integration, review and maintaining a practical backlog, not purchasing Trivy. Objection "Can you certify compliance?": no. Objection "Can you access production?": not in this pilot.

## Delivery automation after authorization
Stage A: manually validate one sample and real delivery time. Stage B: customer-owned CI running a provenance-verified, pinned tool, sanitized restricted artifacts, reviewer checks, and explicit stop/revocation. Stage C: automate deduplication, drafts, report generation and approved reminders with no auto-send or auto-change; no unattended remediation. Test failures and coverage gaps, preserve human sign-off. Use customer-owned tooling and keep evidence out of public repos. Never capture secrets in email or reports.

## $0–$100 validation plan
Week 1: use current domain/repository, static preview, existing offline prototype, free public research. No paid ads, subscriptions, API spend or promised costs. Before client delivery confirm actual hosting limits, vendor charges, insurance, employer outside-work boundaries, terms, payment/invoicing, availability and secure evidence handling. Any cost requires explicit approval. Do not assume all delivery costs are zero.
- Day 1: review demo and branding, license/provenance checklist, contact setup.
- Day 2: verify 20 prospects and manually review relevance.
- Day 3: approve outreach and start a small transparent batch.
- Days 4–5: discovery and demo; record objections and willingness to pay.
- Days 6–7: revise offer; only accept a pilot after readiness and written authorization.
- Illustrative gross monthly recurring revenue: 1 pilot $999; 3 $2,997; 5 $4,995, excluding setup, costs, tax, fees and time. Not forecast net income. Start with one; record delivery hours and margin before scaling.

## Go/no-go gates
Commercial hosting stage/HTTPS and owner-controlled inquiry receipt, outside-work clearance, account protections, final scope/capacity and price/quote, reviewed commercial terms, secure evidence channel, invoice/payment process. Per engagement, asset ownership and permission, written allowed actions/time/window, stop/revocation, third-party permissions, customer-approved changes and deletion/retention. Follow existing P001/P004/P005/P027 controls. No real scans, purchases, campaigns, service agreements or revenue are claimed.
