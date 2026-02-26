# ai-lead-router

n8n workflow + Python scripts to score and route inbound leads.

## Stack
- Python 3.10+
- Anthropic Claude (AI scoring)
- n8n (workflow orchestration)
- Slack SDK (notifications)
- gspread (Google Sheets logging)

## Architecture
```
scripts/
  score_lead.py    # Score a lead 0-100 using Claude
  route_lead.py    # Decide routing based on score
  notify.py        # Send Slack notification
workflows/
  lead-router.json # n8n workflow export
data/
  sample_leads.json
```

## Key Files
- `scripts/score_lead.py` — Main scoring logic, calls Claude
- `scripts/route_lead.py` — Routing rules (hot/warm/cold)
- `scripts/notify.py` — Slack message formatting + send

## Conventions
- Scripts callable as CLI: `python scripts/score_lead.py --lead-json '...'`
- Return JSON to stdout for n8n consumption
- Log to stderr only

## Commands
```bash
# Activate venv
.venv\Scripts\activate

# Score a lead
python scripts/score_lead.py

# Test routing
python scripts/route_lead.py
```

## Status
Scaffold only — all functions raise NotImplementedError.
