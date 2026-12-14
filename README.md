# CivicSignal — Smart City Service Intelligence

**Turn scattered civic complaints into an actionable city operations picture.**

CivicSignal is a Python data analytics project that helps city teams understand service-request volume, unresolved work, neighborhood-level backlogs, issue patterns, and cases that may deserve earlier attention.

> Built with **Pandas, NumPy, and Matplotlib**. No paid API, database, or internet connection is required.

## Why this project matters

City service teams often receive reports about potholes, waste collection, streetlights, water leaks, graffiti, and drainage. A raw spreadsheet does not make it easy to see where unresolved work is concentrated or which requests should be reviewed first.

CivicSignal turns a service-request CSV into:
- Operational KPIs and a resolution-rate snapshot.
- Neighborhood backlog and high-priority workload rankings.
- Monthly request and resolution trends.
- An explainable triage queue for open requests.
- A text report, clean CSV exports, and presentation-ready charts.

## Preview

Run the project to generate these charts in `outputs/`:

| Chart | What it answers |
|---|---|
| `monthly_trends.png` | How do requests and resolutions change month to month? |
| `neighborhood_backlog.png` | Where is open work concentrated? |
| `open_issue_types.png` | Which issue categories dominate the open queue? |

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/civicsignal.git
cd civicsignal
```

### 2. Create and activate a virtual environment

**Windows**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and run the project

```bash
pip install -e .
python -m civicsignal
```

The editable-install option uses the included `pyproject.toml`.

### 5. Run tests

```bash
pip install pytest
pytest
```

## Use your own data

```bash
python -m civicsignal --input data/your_requests.csv --output outputs
```

Your CSV must contain these columns:

| Column | Meaning | Example |
|---|---|---|
| `request_id` | Unique request identifier | `REQ-1001` |
| `created_at` | Date received (`YYYY-MM-DD`) | `2025-04-18` |
| `neighborhood` | Area or ward | `Riverside` |
| `issue_type` | Complaint category | `Pothole` |
| `priority` | `Low`, `Medium`, `High`, or `Critical` | `High` |
| `status` | `Open` or `Resolved` | `Open` |
| `resolution_days` | Days taken to resolve; blank if unknown | `6` |

Optional columns such as `resolved_at`, `latitude`, and `longitude` are preserved in the loaded data but are not required for the core analysis.

## How the prioritization works

CivicSignal calculates an intentionally simple, explainable score for each request:

```text
risk_score =
    (priority_weight × 15)
    + (min(request_age_days, 60) × 0.5)
    + (is_open × 20)

Final score is capped between 0 and 100.
```

Priority weights: Low = 1, Medium = 2, High = 3, Critical = 4.

The queue sorts open requests by score and age. This is a **triage heuristic**, not a machine-learning model, a prediction of harm, or a substitute for local service standards. Cities should calibrate weights with domain experts and actual service-level agreements before operational use.

## Project structure

```text
civicsignal/
├── data/
│   └── sample_requests.csv
├── outputs/
├── src/
│   └── civicsignal/
│       ├── __init__.py
│       ├── __main__.py
│       ├── analysis.py
│       ├── report.py
│       └── visualize.py
├── tests/
│   └── test_analysis.py
├── .gitignore
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Data and limitations

The included 1,800+ row dataset is **synthetic demonstration data**, generated with a fixed random seed. It is not real municipal data and should not be presented as evidence about an actual city. Geographic coordinates are illustrative. The sample exists so the project runs immediately and reviewers can reproduce the outputs.

The current prototype does not connect to a live complaint system, validate whether a complaint is genuine, or prove that one neighborhood receives worse service. Differences in counts can reflect population, reporting access, or data coverage. Fairness analysis requires population denominators and reliable service records.

## Hackathon demo script (90 seconds)

1. Explain the city complaint prioritization problem.
2. Run `python -m civicsignal` to show the KPI snapshot.
3. Point out the neighborhood with the largest open workload.
4. Open `outputs/priority_queue.csv` to show the explainable triage list.
5. Show the three charts and explain what decision each one supports.
6. Close with the next step: connect a real city open-data feed and validate the triage rules with municipal staff.

## Roadmap

- [ ] Add a Streamlit dashboard for interactive filtering.
- [ ] Add SLA breach metrics when official SLA targets are available.
- [ ] Add population-normalized neighborhood comparisons.
- [ ] Add geospatial maps using verified location data.
- [ ] Add trend alerts and model evaluation only when enough historical data exists.

## License

MIT — see `LICENSE`.
