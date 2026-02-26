"""Generate and save the n8n lead_router_main.json workflow."""
from __future__ import annotations
import json, pathlib

WORKFLOW = {
    "name": "AI Lead Router",
    "nodes": [
        {
            "id": "1",
            "name": "Webhook",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 1,
            "position": [250, 300],
            "parameters": {
                "path": "lead-router",
                "responseMode": "lastNode",
                "httpMethod": "POST",
            },
        },
        {
            "id": "2",
            "name": "Process Lead (FastAPI)",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4,
            "position": [450, 300],
            "parameters": {
                "method": "POST",
                "url": "http://host.docker.internal:8001/api/leads/process",
                "sendBody": True,
                "bodyContentType": "json",
                "jsonBody": "={{ $json.body }}",
                "options": {},
            },
        },
        {
            "id": "3",
            "name": "Route by Tier",
            "type": "n8n-nodes-base.switch",
            "typeVersion": 2,
            "position": [650, 300],
            "parameters": {
                "mode": "rules",
                "rules": {
                    "values": [
                        {"conditions": {"options": {"caseSensitive": False}, "conditions": [{"leftValue": "={{ $json.tier }}", "rightValue": "hot", "operator": {"type": "string", "operation": "equals"}}]}, "renameOutput": True, "outputKey": "hot"},
                        {"conditions": {"options": {"caseSensitive": False}, "conditions": [{"leftValue": "={{ $json.tier }}", "rightValue": "warm", "operator": {"type": "string", "operation": "equals"}}]}, "renameOutput": True, "outputKey": "warm"},
                    ]
                },
                "fallbackOutput": "extra",
            },
        },
        {
            "id": "4",
            "name": "Hot Lead",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3,
            "position": [850, 150],
            "parameters": {
                "assignments": {"assignments": [{"id": "1", "name": "priority", "value": "URGENT", "type": "string"}]},
                "options": {},
            },
        },
        {
            "id": "5",
            "name": "Warm Lead",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3,
            "position": [850, 300],
            "parameters": {
                "assignments": {"assignments": [{"id": "1", "name": "priority", "value": "NORMAL", "type": "string"}]},
                "options": {},
            },
        },
        {
            "id": "6",
            "name": "Cold Lead",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3,
            "position": [850, 450],
            "parameters": {
                "assignments": {"assignments": [{"id": "1", "name": "priority", "value": "LOW", "type": "string"}]},
                "options": {},
            },
        },
        {
            "id": "7",
            "name": "Respond",
            "type": "n8n-nodes-base.respondToWebhook",
            "typeVersion": 1,
            "position": [1050, 300],
            "parameters": {
                "respondWith": "json",
                "responseBody": "={{ JSON.stringify($json) }}",
                "options": {},
            },
        },
    ],
    "connections": {
        "Webhook": {"main": [[{"node": "Process Lead (FastAPI)", "type": "main", "index": 0}]]},
        "Process Lead (FastAPI)": {"main": [[{"node": "Route by Tier", "type": "main", "index": 0}]]},
        "Route by Tier": {
            "main": [
                [{"node": "Hot Lead", "type": "main", "index": 0}],
                [{"node": "Warm Lead", "type": "main", "index": 0}],
                [{"node": "Cold Lead", "type": "main", "index": 0}],
            ]
        },
        "Hot Lead":  {"main": [[{"node": "Respond", "type": "main", "index": 0}]]},
        "Warm Lead": {"main": [[{"node": "Respond", "type": "main", "index": 0}]]},
        "Cold Lead": {"main": [[{"node": "Respond", "type": "main", "index": 0}]]},
    },
    "settings": {"executionOrder": "v1"},
}


def main() -> None:
    out = pathlib.Path(__file__).parent.parent / "workflows" / "lead_router_main.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(WORKFLOW, indent=2))
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
