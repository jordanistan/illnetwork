# ILL Network — modern landing

Owner-approved redesign for ILL Network's parent-brand positioning. An isolated
dependency-free static site; not a replacement for the existing scanner UI or
shared 14-domain educational generator. The latter remains under the P009 claim.

## Design preview

From the repository root (Python 3.10+):

```sh
python3 illnetwork-landing/build.py --mode preview --output _illnetwork-review
python3 -m http.server 8080 --directory _illnetwork-review
```

Visit http://localhost:8080. The preview has no inquiry, payment, booking,
account, upload, data capture, analytics or external resource loads. Search
indexing is discouraged. Links to existing public content are ordinary
navigation; the synthetic sample is from the P091 prototype, not a live scan.

## Separate reviewed production inquiry export

```sh
python3 illnetwork-landing/build.py --mode production --output _illnetwork-production
python3 -m unittest discover -s illnetwork-landing -p 'test_*.py' -v
```

Both builds require a fresh output directory. Production includes one
explicit user-controlled mailto to the established public professional
recipient, and no automatic email, form, booking, checkout or software access.
It is not authority to accept payment, perform scans or enter a customer
agreement. Prices are labeled proposed and AppSec pilot not yet purchasable.

## Hosting handoff (not executed by this task)

A commercial static host such as Cloudflare Pages can build just this source:

- repository: jordanistan/illnetwork
- production branch: main after reviewed merge
- project root: repository root
- build command: python3 illnetwork-landing/build.py --mode production --output _illnetwork-production
- output directory: _illnetwork-production
- use a separate verified preview hostname first; no routing changes
- check local file set, HTTPS, CSP and response headers, mobile layout,
  product/source links, privacy page, and harmless owner-controlled inquiry
  receipt/reply. Confirm production readiness under P001, P004 and P027.
- review exact DNS and mail records and rollback plan before attachment of
  ill.network, and preserve existing DNS/email routing until verified.
- GitHub Pages remains the educational review surface; do not place the
  production inquiry artifact there.

Current central custom-domain routing has an unresolved owner/admin gate.
No DNS, live deployment, commercial hosting, payment or service launch is
performed or claimed by this source change. Preserve the native scanner,
central catalog, other domains, downloaded resources and historic designs.
