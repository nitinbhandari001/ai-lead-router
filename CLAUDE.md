# ai-lead-router

**Status: Implemented**

FastAPI webhook pipeline — AI scoring (Groq/Gemini/OpenRouter + heuristics), rule-based routing, Slack notifications, Google Sheets logging.

## Stack
- Python 3.10+ / FastAPI / uvicorn
- Multi-provider AI: Groq → Gemini → OpenRouter → heuristics
- Slack SDK, gspread, structlog

## Package Layout
```
src/            # main package
  app.py        # FastAPI factory
  config.py     # Settings (env vars)
  models.py     # Pydantic models
  exceptions.py
  routes/       # health, leads
  services/     # ai, scorer, router, notifier, sheets, container
  storage/      # memory.py (in-memory store)
scripts/        # CLI wrappers + simulate_leads, export_n8n_workflow
workflows/      # lead_router_main.json (n8n import)
tests/          # 14 tests, all passing
data/           # sample_leads.json (30 leads), leads_log.csv (CSV fallback)
```

## Commands
```bash
# Run server
py -m uvicorn src.app:app --port 8001 --reload

# Tests
py -m pytest tests/ -v

# Simulate 30 leads
py scripts/simulate_leads.py

# Score a lead
py scripts/score_lead.py --lead-json '{"id":"x","first_name":"A","last_name":"B","email":"a@corp.com","source":"referral"}'

# Regen n8n workflow
py scripts/export_n8n_workflow.py
```

## Scoring Tiers
- hot: score >= 80 → senior_rep / 1h SLA
- warm: score >= 50 → mid_rep / 24h SLA
- cold: score < 50 → nurture_queue / 72h SLA
