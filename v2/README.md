# FlowChain 2.0

Industrial Operations & Supply Chain Intelligence

A redesigned portfolio application using the **Petroleum & Copper — Industrial Control Room** identity. The interface features horizontal module navigation, Barlow Condensed / IBM Plex Sans / DM Mono typography, an interactive industrial-site performance ledger, a maintenance workboard, stock-level visualizations and request-review workflows. The fonts are served locally with their open-font licenses. This is a development preview; the existing repository's original site, dataset and Power BI report remain unchanged.

## Run locally

From the repository root:

```powershell
cd v2
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 and choose a demo role. The server creates a separate sample workspace with SQLite-backed operational records and enables demo-only role switching.

To exercise actual local account registration and approval, configure an administrator password **before the first start** (or restart before creating an administrator). Choose a private, strong password; never commit it. In PowerShell, use a secret environment variable, `FLOWCHAIN_ADMIN_PASSWORD` (12–128 characters), and set `FLOWCHAIN_ADMIN_EMAIL` to your chosen local administrator address. Start the server again. New registrations require administrator approval. Local account role changes revoke existing sessions.

## Access model

| Role | Read access | Write access |
|---|---|---|
| System administrator | All modules | All operational actions and account review |
| Operations manager | Assets, maintenance, suppliers, inventory, requests, analytics | Asset condition, work orders, requests and review |
| Maintenance engineer | Assets, maintenance, inventory, own requests | Work orders and own request creation |
| Procurement specialist | Suppliers, inventory, own requests | Supplier records, stock adjustment, request creation |
| Executive viewer | Historical analytics and overview | None |

All roles can view the aggregate historical overview. The local backend enforces the policy on each API action; role-based navigation is not the security boundary. Demo role switching is not available to local account sessions.

## Public demonstration mode

Serve only `static/` with a static web host for a browser-only demonstration. On hosts without the API, the application uses in-memory sample records, permits demo role selection, and does not collect login credentials. Role checks in browser mode are illustrative, not access security. Reloading resets the browser workspace. The private repository remains private; public publishing is a separate decision.

## Data and scope

- The original historical observations are copied into `data/operations.csv`; `generate_seed.py` transforms them into `static/seed.json`.
- Historical observations: 120 records, 68 distinct assets, six industrial sites, April–August 2026.
- Asset register derived from latest observations; condition categories are illustrative interpretations of recorded risk.
- Maintenance, suppliers, inventory and requests are synthetic, independent sample workflows.
- No real-time facility telemetry or external enterprise connectivity. Header photography is an illustrative generated visual, not a real facility photograph.
- Monetary values retain source units, whose currency is unspecified.
- The Power BI theme and proposed layout are under `powerbi/`; the original PBIX has not been changed.

## Validation

```sh
python -m unittest discover -s tests -v
node --check static/app.js
node tests/test_frontend.js
```

The local server is a portfolio prototype, not a hardened production service. Before internet-facing authenticated deployment, add verified accounts, password reset, HTTPS and secure cookie settings, secret management, backups, rate limits and resource quotas, deployment monitoring, a security review and appropriate isolation.
