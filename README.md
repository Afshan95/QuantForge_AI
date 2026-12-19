# QuantForge AI
**Engineering Financial Intelligence.**

Agentic Financial Engineering & Quantitative Intelligence Platform.

## Included in this expanded development package
- Streamlit application with financial engineering, risk, forecasting, optimisation and impact workbenches.
- Deterministic Python engines: NPV, IRR, CAPM, WACC, DCF, Monte Carlo NPV, sensitivity analysis, moving-average forecasting, budget allocation and impact indicators.
- Seven-agent architecture scaffold: six analytical agents plus Impact Assessment, coordinated by an orchestrator.
- Markdown decision report export and unit tests.
- Optional Groq dependency reserved for the next integration milestone. The current workflow does not require an API key and does not pretend that the agents are fully LLM-autonomous.

## Windows setup
```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```
Run tests:
```powershell
pytest -q
```

## GitHub
Create a new repository named `QuantForge-AI`, then in this project directory:
```powershell
git init
git add .
git commit -m "Build QuantForge AI expanded foundation"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```
Never commit API keys. Add `.streamlit/secrets.toml` locally (it is ignored by Git):
```toml
GROQ_API_KEY = "your-key"
```
The key is not consumed by this version yet; it is a placeholder for the planned LLM integration.

## Architecture
- `engines/`: deterministic, testable financial and quantitative calculations.
- `agents/`: specialised analytical roles and orchestration scaffold.
- `utils/`: validation, tabular ingestion and report generation.
- `tests/`: regression tests for core calculations.
- `app.py`: Streamlit user interface.

## Important limitations
This is an expanded functional prototype, not a production-ready autonomous financial decision system. Agent roles currently provide structured analytical guidance; they do not yet invoke an LLM or tools dynamically. The forecast is a simple moving average. Monte Carlo uses independent triangular cash-flow distributions. Budget optimisation is a single-period 0/1 knapsack model. CSV/Excel ingestion is supported as a utility but is not yet wired to a full statement-mapping workflow. PDF/OCR, audited financial statement extraction, LangGraph tool calling, Groq integration, database/authentication, audit logging, role-based permissions, deployment automation and model governance remain planned milestones.

## Development roadmap
1. **Data foundation:** schema, CSV/Excel upload UI, validation, reconciliation, currency and period handling.
2. **Financial model suite:** three-statement model, debt schedules, working capital, tax, depreciation, DCF and valuation checks.
3. **Risk engineering:** correlated drivers, scenario manager, stress tests, distributions fitted to historical data, backtesting.
4. **Quantitative analytics:** regression, ARIMA/ETS, forecast evaluation, anomaly detection and explainability.
5. **Optimisation:** multi-period capital allocation, constraints, integer programming and risk-adjusted objective functions.
6. **Impact framework:** baselines, evidence references, boundaries, units, attribution, uncertainty and impact reporting.
7. **Agentic layer:** LangGraph state machine, Groq model adapter, typed tool schemas, bounded tool permissions, retries and human approval gates.
8. **Enterprise layer:** Supabase/PostgreSQL, authentication, tenant isolation, audit trail, versioned assumptions and encrypted secrets.
9. **Quality & governance:** test coverage, financial model validation, prompt-injection defence, model evaluation, reproducibility and disclaimers.
10. **Release:** CI, deployment, monitoring, backups, documentation and user acceptance testing.

## Suggested learning sequence
Python functions and testing → time value of money → NPV/IRR → CAPM/WACC → DCF → probability and distributions → Monte Carlo → forecasting and backtesting → optimisation → impact measurement → LLM fundamentals → LangGraph agent orchestration → security and governance.


## Groq live AI and automatic demo fallback
- Add `GROQ_API_KEY` to local `.streamlit/secrets.toml` and Streamlit Cloud → App → Settings → Secrets.
- Optional: set `GROQ_MODEL` (default: `llama-3.3-70b-versatile`).
- The workflow calls Groq for six specialist analyses and a strategic synthesis.
- A missing key, invalid credentials, permission failure, quota/rate limit, model error, or persistent network failure causes the entire workflow to use clearly labelled deterministic demo outputs.
- A successful complete workflow marks the session as LIVE AI. A later successful request can restore LIVE AI after a previous failure.
- The finance engines remain deterministic and do not depend on Groq.
- A configured key is not labelled LIVE until a real model response succeeds.

Local secrets file (never commit it):
```toml
GROQ_API_KEY = "your-groq-key"
# Optional:
GROQ_MODEL = "llama-3.3-70b-versatile"
```

## Copyright and licence
Copyright (c) 2026 Afshan Ghulam Hussain. All Rights Reserved.
The proprietary terms are in `LICENSE`. Third-party dependencies remain under their own licences.
