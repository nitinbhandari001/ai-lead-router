# n8n Workflow Import Instructions

## Prerequisites
- n8n running at http://localhost:5678
- Login: admin / admin

## Import Steps

1. Open n8n at http://localhost:5678
2. Click **Workflows** → **Import from File**
3. Select `lead-router.json` from this directory
4. Click **Save** then **Activate**

## Workflow Overview

The `lead-router` workflow:
1. **Webhook trigger** — receives inbound lead JSON (POST /webhook/lead)
2. **Score Lead** — calls `python scripts/score_lead.py` via Execute Command node
3. **Route Lead** — calls `python scripts/route_lead.py` with score output
4. **Branch on tier** — Switch node routes hot/warm/cold differently
5. **Notify** — calls `python scripts/notify.py` to send Slack + log to Sheets
6. **Response** — returns routing decision to webhook caller

## Environment Variables in n8n

Set these in n8n Settings → Environment Variables:
- `ANTHROPIC_API_KEY`
- `SLACK_BOT_TOKEN`
- `SLACK_CHANNEL_LEADS`
- `GOOGLE_SHEETS_ID`

## Testing

Send a test lead:
```bash
curl -X POST http://localhost:5678/webhook/lead \
  -H "Content-Type: application/json" \
  -d @data/sample_leads.json[0]
```
