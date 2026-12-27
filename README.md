<h1 align="center">FLOWCHAIN</h1>

<p align="center">
  <strong>Industrial Operations & Supply Chain Intelligence</strong>
</p>

<p align="center">
  An interactive operational platform connecting asset performance, maintenance, suppliers, inventory, workflow management, access governance, and historical analytics.
</p>

<p align="center">
  <a href="https://danalhazmi.github.io/FlowChain-Industrial-Operations-Supply-Chain-Intelligence/"><strong>VIEW INTERACTIVE PLATFORM →</strong></a>
</p>

<p align="center">
  <strong>6</strong> Industrial Sites &nbsp;&nbsp;·&nbsp;&nbsp;
  <strong>68</strong> Distinct Assets &nbsp;&nbsp;·&nbsp;&nbsp;
  <strong>120</strong> Historical Observations &nbsp;&nbsp;·&nbsp;&nbsp;
  <strong>5</strong> Operating Roles
</p>

<br>

---

## 01 | THE CHALLENGE

Industrial operations generate information across equipment, maintenance, procurement, inventory, and performance reporting. When these areas are managed separately, teams may struggle to understand operational conditions, coordinate work, and make informed decisions.

FlowChain demonstrates a connected operating environment designed around three questions:

1. How can teams examine asset conditions and site performance in one workspace?
2. How can maintenance, procurement, and operational requests move through defined workflows?
3. How can access permissions and historical analytics support accountable decision-making?

<br>

---

## 02 | SYSTEM SCOPE

| Module | Capability |
|---|---|
| **Control Room** | Historical operational indicators, site comparisons, and workspace navigation |
| **Equipment Register** | Asset observations, condition categories, and equipment records |
| **Maintenance Workboard** | Create work orders and manage status transitions |
| **Supplier Network** | Supplier qualification, delivery indicators, and record management |
| **Stockroom** | Review spare parts, reorder thresholds, and authorized adjustments |
| **Operational Requests** | Submit, review, approve, reject, and complete requests |
| **Performance Analytics** | Historical asset observations, efficiency, cost, risk, and downtime |
| **Access Management** | Review sample access requests and assign roles |
| **Audit Journal** | Review recorded workspace events |

<br>

---

## 03 | INTERACTIVE PLATFORM

The public browser demonstration is designed for hands-on exploration. No account, password, or personal information is required. Select an operating role, navigate the modules it can access, and try the available workflows.

Suggested exploration:

1. Open the control room and select an industrial site.
2. Choose Maintenance Engineer and create or update a work order.
3. Switch to Procurement Specialist to review supplier records and adjust inventory.
4. Submit an operational request and review it as Operations Manager.
5. Explore administrative account-review and audit functions using the System Administrator role.
6. Switch to Executive Viewer for read-only analytics.

The browser demonstration uses historical example observations and synthetic workflow records. Changes are confined to the current browser workspace and reset on reload. Browser role restrictions are illustrative, not a production security boundary.

<br>

---

## 04 | ACCESS MODEL

| Role | Relevant permissions |
|---|---|
| **System Administrator** | All operational modules, access review, role assignment, and audit events |
| **Operations Manager** | Operational oversight, maintenance workflows, asset condition, and request approvals |
| **Maintenance Engineer** | Equipment and stock visibility, maintenance updates, and own operational requests |
| **Procurement Specialist** | Supplier management, inventory adjustments, and own operational requests |
| **Executive Viewer** | Read-only overview and historical performance analytics |

For local execution, the Python service also supports account registration, approval, hashed passwords, session checks, server-enforced role permissions, SQLite persistence, and audit events. The hosted demonstration does not expose this local authentication service.

<br>

---

## 05 | DATA & ARCHITECTURE

The historical example dataset contains 120 asset observations across 68 distinct assets and six industrial sites, covering April–August 2026. Recorded metrics include downtime, efficiency, repair cost, risk, inventory observations, and loss. Operational workflows such as maintenance, supplier management, and request approval use synthetic records for demonstration.

FlowChain supports two execution modes:

| Mode | Implementation |
|---|---|
| **Public interactive demonstration** | HTML, CSS, JavaScript, in-memory records, and browser-based role simulation |
| **Local application** | FastAPI, Python, SQLite, API-level role checks, and persistent workspace records |

The repository also retains the original Power BI report and data files, with a new Petroleum & Copper report theme provided in `v2/powerbi/`. The original PBIX report has not been modified.

The application is a portfolio prototype, not a live industrial telemetry system. The local service is not intended for public production deployment without further security and operational review.

<br>

---

## 06 | PROJECT STRUCTURE

```text
FlowChain-Industrial-Operations-Supply-Chain-Intelligence/
├── v2/
│   ├── static/             # Interactive platform, styles, fonts, sample data
│   ├── data/               # Historical operational observations
│   ├── powerbi/            # Theme and redesign guidance
│   ├── tests/              # Backend and browser-logic validation
│   ├── server.py           # Local FastAPI application
│   ├── generate_seed.py
│   └── requirements.txt
├── FlowChain_Dashboard.pbix
├── FlowChain_Data.xlsx
├── definition/             # Original Power BI report definitions
├── StaticResources/
└── README.md
```

The original website files are retained for project history. GitHub Pages serves the redesigned static application from the `gh-pages` branch.

<br>

---

## 07 | INSTALLATION & EXECUTION

The interactive browser workspace is accessible through GitHub Pages when published. For local server execution, see [installation and configuration](v2/README.md).

```bash
cd v2
python -m venv .venv
# Activate the virtual environment for your operating system.
pip install -r requirements.txt
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`. To exercise local account approval, configure the administrator environment variables as described in the local setup guide.

<br>

---

<p align="center">
  <strong>Designed & Developed by Dana Alhazmi</strong>
</p>

<p align="center">
  Systems Analysis · Operational Workflows · Data Modeling · Access Governance · Visual Design
</p>
