# DriverFlow AI

**Risk-aware driver allocation and intelligent repositioning for on-demand driver services.**

A research prototype by Arya Biswas exploring how cancellation risk, pickup travel costs, compensation budgets and local demand can inform dispatch decisions. All data and scenarios are synthetic; this is not a production integration or an evaluation on real company data.

> **Repository status:** Project documentation and selected experiment outputs are available. The complete Python source and datasets still need to be uploaded; the setup instructions below describe the original prototype.

## Features

- Discrete-time logistic hazard model estimates conditional cancellation risk in five-minute intervals. Overall cancellation probability is `1 - product(1 - interval_risk)`.
- Risk-aware route evaluation compares driver expected income, cancellation losses and expected compensation.
- Two-stage mixed-integer linear programming (MILP) first maximises assignments, then maximises expected earnings under one-to-one matching and compensation budget constraints.
- Poisson regression forecasts hourly demand across five Kolkata zones, using a chronological train/test split.
- Individual, collective and minimum-earnings-constrained repositioning strategies.
- Baseline benchmarks, sensitivity experiments, 1,000 simulated windows and a Streamlit dashboard.

## Architecture

```mermaid
flowchart TD
  A[Synthetic bookings] --> B[Cancellation hazard model]
  B --> C[Route and compensation evaluation]
  C --> D[Two-stage MILP dispatch]
  E[Synthetic hourly demand] --> F[Poisson demand forecast]
  F --> G[Collective and fair repositioning]
  D --> H[Benchmark and sensitivity analysis]
  C --> I[City simulation]
  G --> I
  I --> J[Streamlit dashboard]
  B --> J
  F --> J
```

## Recorded synthetic results

The included CSV files contain original experiment outputs, not real-world performance estimates.

| Dispatch strategy | Assigned | Expected completed | Expected driver income (INR) | Expected company expense (INR) | Loss per assigned booking (INR) |
|---|---:|---:|---:|---:|---:|
| Nearest driver | 64 | 56.77 | 15,718.06 | 34.96 | 1.12 |
| Greedy allocation | 65 | 57.20 | 16,045.71 | 34.90 | 1.02 |
| Fixed compensation + MILP | 85 | 71.62 | 20,133.73 | 34.97 | 1.48 |
| DriverFlow AI | 88 | 73.69 | 20,961.63 | 34.76 | 1.47 |

DriverFlow recorded 29.8% more expected completions than nearest-driver dispatch, but greater loss per assigned booking than nearest-driver and greedy dispatch.

| Repositioning strategy | Mean completed | Mean net group income (INR) | Mean relocation expense (INR) |
|---|---:|---:|---:|
| All stay | 4.455 | 984.775 | 0 |
| Independent | 6.045 | 836.070 | 500 |
| Collective | 7.219 | 1,361.910 | 235 |
| Fair DriverFlow | 7.125 | 1,376.185 | 200 |

Fair DriverFlow recorded 39.7% greater mean net group income than all-stay, while slightly reducing completions relative to collective repositioning. See the benchmark, city simulation and sensitivity CSVs for details.

## Quick start

Use Python 3.11 or 3.12, from the repository root. Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe train_survival.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux use `.venv/bin/python` instead of `.\.venv\Scripts\python.exe`. The trained `survival_model.pkl` is generated locally rather than distributed as a serialized binary. The dashboard uses the included CSV outputs.

### Reproduce experiments

After activating the environment, run these from the root in order. Close any plots to continue.

```sh
python generate_data.py
python train_survival.py
python benchmark.py
python sensitivity.py
python demand_forecast.py
python repositioning.py
python collective_repositioning.py
python fair_repositioning.py
python city_simulation.py
```

## Source map

| File | Role |
|---|---|
| `main.py` | Early mathematical experiments |
| `generate_data.py`, `analyse_data.py` | Synthetic booking generation and exploration |
| `train_model.py`, `train_survival.py` | Baseline and interval-based cancellation models |
| `optimisation_engine.py`, `dispatch.py`, `dispatch_solver.py` | Route evaluation, allocation and MILP solver |
| `benchmark.py`, `sensitivity.py` | Dispatch evaluation and scenario comparisons |
| `demand_forecast.py` | Synthetic demand generation and forecasting |
| `repositioning.py`, `collective_repositioning.py`, `fair_repositioning.py` | Repositioning experiments |
| `city_simulation.py` | Integrated synthetic simulation |
| `app.py` | Streamlit dashboard |

## Limitations and next steps

- Synthetic outcomes depend on assumed cancellation, travel cost, demand and compensation models. Real-world generalisation is unverified.
- The cancellation model learns from simulated labels, not actual customer behaviour. Validate and calibrate on consented, anonymised real data before deployment.
- Fairness constraints use modelled expected earnings, not guaranteed individual outcomes.
- Research scripts execute experiments at import time. Separating reusable functions, adding automated tests and configuration, and measuring runtime at scale are future improvements.
- No live booking integration, real-time routing or autonomous LLM agent is implemented. This is an applied ML and optimisation project, not an agentic AI system.

## Author

Arya Biswas — B.Tech CSE (AI & ML). [GitHub](https://github.com/Arya-chiru)