# Architecture — ai-lead-router

## Overview

n8n workflow orchestrates Python scripts to score, route, and notify on inbound leads.

## Component Diagram

```
Inbound Lead (webhook / form / CRM)
       │
       ▼
  n8n Workflow
  ┌────────────────────────────────┐
  │  Webhook → Score → Route       │
  │  → Branch(hot/warm/cold)       │
  │  → Notify                      │
  └────────────────────────────────┘
       │           │           │
       ▼           ▼           ▼
  score_lead   route_lead   notify
  (Claude AI)  (rules)     (Slack + Sheets)
```

## Scripts

| Script | Input | Output |
|--------|-------|--------|
| `score_lead.py` | Lead JSON | `{score, tier, reasoning}` |
| `route_lead.py` | Lead + score | `{destination, sla_hours, ...}` |
| `notify.py` | Lead + score + routing | Slack msg + Sheets row |

## Routing Rules

| Tier | Score Range | Destination | SLA |
|------|-------------|-------------|-----|
| Hot  | 75-100 | enterprise_sales | 1h |
| Warm | 40-74  | smb_sales | 24h |
| Cold | 0-39   | nurture_sequence | 72h |

## TODO
- [ ] Implement score_lead with Claude
- [ ] Implement Sheets logging
- [ ] Export n8n workflow JSON
- [ ] Add webhook authentication
