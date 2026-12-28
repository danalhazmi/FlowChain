<p align="center">
  <img src="assets/flowchain-showcase.webp" alt="FlowChain — Industrial Operations & Supply Chain Intelligence" width="100%">
</p>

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

### Landing Page

The public entry point introduces the platform and its industrial operating context.

<p align="center">
  <img src="assets/01-landing-page.webp" alt="Landing Page" width="75%">
</p>


### Operations Control Room

Historical efficiency, downtime, site performance, and the work queue. The view shown uses the Procurement Specialist role, so navigation reflects its permissions.

<p align="center">
  <img src="assets/02-operations-overview.webp" alt="Operations Control Room" width="75%">
</p>


### Equipment Register

Review asset conditions, risk, efficiency, and equipment records.

<p align="center">
  <img src="assets/03-equipment-register.webp" alt="Equipment Register" width="75%">
</p>


### Maintenance Workboard

Track work orders across opening, scheduling, execution, completion, and cancellation.

<p align="center">
  <img src="assets/04-maintenance-workboard.webp" alt="Maintenance Workboard" width="75%">
</p>


### Supplier Directory

Monitor qualification status, delivery performance, lead times, and supplier risk.

<p align="center">
  <img src="assets/05-supplier-network.webp" alt="Supplier Directory" width="75%">
</p>


### Stockroom

Compare available spare parts with reorder thresholds and make authorized adjustments.

<p align="center">
  <img src="assets/06-inventory.webp" alt="Stockroom" width="75%">
</p>


### Request Approvals

Follow operational requests through their review and approval stages.

<p align="center">
  <img src="assets/07-operational-requests.webp" alt="Request Approvals" width="75%">
</p>


### Performance Intelligence

Explore historical efficiency, risk, downtime, repair costs, and recorded losses.

<p align="center">
  <img src="assets/08-performance-analytics.webp" alt="Performance Intelligence" width="75%">
</p>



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

### Operating Role Selection

Visitors can select one of five demonstration roles without credentials.

<p align="center">
  <img src="assets/11-role-selection.webp" alt="Operating Role Selection" width="75%">
</p>


### Access Directory

Review sample user accounts, assigned roles, and approval status.

<p align="center">
  <img src="assets/09-access-management.webp" alt="Access Directory" width="75%">
</p>


### Account Access Review

Administrators can select an assigned role and record a decision for a pending sample access request.

<p align="center">
  <img src="assets/12-access-review.webp" alt="Account Access Review" width="75%">
</p>


### Audit Journal

Inspect recorded workspace events; this example shows two role-selection events.

<p align="center">
  <img src="assets/10-audit-trail.webp" alt="Audit Journal" width="75%">
</p>



<br>

---

## 05 | DATA & ARCHITECTURE

The historical example dataset contains 120 asset observations across 68 distinct assets and six industrial sites, covering April–August 2026. Recorded metrics include downtime, efficiency, repair cost, risk, inventory observations, and loss. Operational workflows such as maintenance, supplier management, and request approval use synthetic records for demonstration.

### System Architecture

Historical source data is prepared into shared example records, supporting both the browser demonstration and the local Python application.

<p align="center">
  <img src="assets/flowchain-system-architecture.png" alt="FlowChain system architecture and execution modes" width="80%">
</p>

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
├── assets/                 # Portfolio showcase, screenshots and architecture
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
