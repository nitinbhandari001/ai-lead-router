# Architecture

## Flow

```mermaid
flowchart TD
    A[n8n Webhook] --> B[HTTP Request to FastAPI]
    C[Direct POST] --> B
    B --> D[LeadInput Validation]
    D --> E[ScorerService]
    E --> F{AI Available?}
    F -->|Yes| G[Groq / Gemini / OpenRouter]
    F -->|No| H[Heuristic Scorer]
    G --> I[ScoreResult]
    H --> I
    I --> J[RouterService]
    J --> K{Tier}
    K -->|hot ge 80| L[senior_rep_queue / 1h SLA]
    K -->|warm ge 50| M[mid_rep_queue / 24h SLA]
    K -->|cold lt 50| N[nurture_queue / 72h SLA]
    L & M & N --> O[NotifierService]
    O --> P{Slack token?}
    P -->|Yes| Q[Slack Block Kit]
    P -->|No| R[structlog]
    L & M & N --> S[SheetsService]
    S --> T{Creds?}
    T -->|Yes| U[Google Sheets]
    T -->|No| V[data/leads_log.csv]
    L & M & N --> W[MemoryStore]
```

## Package Layout

```
src/
  app.py              FastAPI factory, lifespan
  config.py           Settings dataclass (env vars)
  models.py           Pydantic models
  exceptions.py       Custom exception hierarchy
  routes/
    health.py         GET /health
    leads.py          POST/GET /api/leads/*
  services/
    __init__.py       ServiceContainer
    ai.py             LLMProvider + AIService
    scorer.py         ScorerService (AI + heuristic)
    router.py         RouterService (rule-based)
    notifier.py       NotifierService (Slack + log)
    sheets.py         SheetsService (Sheets + CSV)
  storage/
    memory.py         MemoryStore (dict + asyncio.Lock)
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /health | Health + lead count |
| POST | /api/leads/ingest | Validate + store lead |
| POST | /api/leads/{id}/score | Score stored lead |
| POST | /api/leads/{id}/route | Route scored lead |
| POST | /api/leads/{id}/process | Full pipeline on stored lead |
| POST | /api/leads/process | Ingest + score + route (n8n) |
| GET | /api/leads/{id} | Get lead by id |
| GET | /api/leads | List all (filter: tier, status) |

## Scoring Rules (Heuristic)

| Signal | Points |
|--------|--------|
| Business email (non-freemail) | +10 |
| Has company | +10 |
| Has phone | +10 |
| Company size 201-5000+ | +5 to +15 |
| Budget >$50k | +25 |
| Budget >$10k | +15 |
| Source: referral/YC | +15 |
| Source: linkedin/gartner | +10 |
| Source: website/webinar/event | +5 |
| Detailed message (>50 chars) | +10 |
| UTM campaign tracked | +5 |
| Target industry | +10 |
| Senior title (VP/C-suite/etc.) | +20 |
| Mid title (Manager/Lead) | +10 |

Tiers: >=80 hot, >=50 warm, <50 cold
