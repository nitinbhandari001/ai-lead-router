# AI Lead Router

FastAPI webhook pipeline with AI scoring (Groq/Gemini/OpenRouter), rule-based routing, Slack notifications, and Google Sheets logging.

## Quickstart

```bash
cd ai-lead-router
pip install -e ".[dev]"
cp .env.template .env   # fill in keys

# Start server
py -m uvicorn src.app:app --port 8001 --reload

# Health check
curl http://localhost:8001/health

# Process a lead
curl -X POST http://localhost:8001/api/leads/process \
  -H "Content-Type: application/json" \
  -d '{"id":"l1","first_name":"Sarah","last_name":"Chen","email":"s@corp.io","title":"VP Engineering","company":"Corp","company_size":500,"industry":"SaaS","source":"referral"}'

# Simulate all 30 sample leads
py scripts/simulate_leads.py --count 5
```

## Config (.env)

| Key | Description |
|-----|-------------|
| GROQ_API_KEY | Groq cloud key (primary LLM) |
| GEMINI_API_KEY | Gemini key (fallback) |
| OPENROUTER_API_KEY | OpenRouter key (fallback) |
| SLACK_BOT_TOKEN | Slack bot token |
| SLACK_CHANNEL_HOT | Channel for hot leads (default: leads-hot) |
| GOOGLE_SERVICE_ACCOUNT_EMAIL | GCP service account email |
| GOOGLE_PRIVATE_KEY | GCP private key (newlines as \n) |
| GOOGLE_SHEETS_ID | Spreadsheet ID |

Graceful fallbacks: no AI keys → heuristic scoring; no Slack → structlog; no Sheets → `data/leads_log.csv`.

## n8n Integration

1. Start n8n: `docker compose up -d` (from portfolio root)
2. Open http://localhost:5678
3. Import `workflows/lead_router_main.json`
4. Activate workflow
5. POST to n8n webhook: `http://localhost:5678/webhook/lead-router`

The n8n workflow calls `http://host.docker.internal:8001/api/leads/process` (docker-to-host bridge).

## Tests

```bash
py -m pytest tests/ -v
```

## CLI Scripts

```bash
# Score a lead
py scripts/score_lead.py --lead-json '{"id":"x","first_name":"A","last_name":"B","email":"a@corp.com","source":"referral"}'

# Route a scored lead
py scripts/route_lead.py --input '{"lead":{...},"score":{...}}'

# Notify
py scripts/notify.py --input '{"lead":{...},"score":{...},"routing":{...}}'

# Regenerate n8n workflow JSON
py scripts/export_n8n_workflow.py
```

## Architecture

See [docs/architecture.md](docs/architecture.md) for flow diagram, endpoint table, and scoring rules.
