"""
Refund Processor Lambda — Safe Simulation Mode

This implementation deliberately does not execute financial transactions,
persist refund records, or generate real shipping labels.

It preserves the existing AgentCore Gateway tool contract while making
simulation behavior explicit to the agent and customer.
"""

import json
import math
import secrets
from datetime import datetime, timezone


def _response(status_code: int, body: dict) -> dict:
    """Return a JSON-compatible Gateway Lambda response."""
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def _resolve_tool_name(context) -> str:
    """Resolve the Gateway-provided tool name safely."""
    client_context = getattr(context, "client_context", None)
    custom = getattr(client_context, "custom", None) or {}

    raw_tool = custom.get("bedrockAgentCoreToolName", "")

    if not isinstance(raw_tool, str):
        return ""

    return raw_tool.split("___", 1)[-1]


DEMO_ORDER_IDS = frozenset({"ORD-001", "ORD-002"})


def _valid_order_id(value) -> bool:
    """Allow only orders belonging to the single demo customer."""
    return isinstance(value, str) and value.upper() in DEMO_ORDER_IDS


def _handle_initiate_refund(event: dict) -> dict:
    """
    Return a simulation result only.

    No financial transaction is initiated or approved.
    """
    order_id = event.get("order_id")
    reason = event.get("reason")
    amount = event.get("amount")

    if not _valid_order_id(order_id):
        return _response(400, {
            "error": "The order is invalid or unavailable in this demonstration.",
            "simulation": True,
        })

    if not isinstance(reason, str) or not reason.strip() or len(reason) > 500:
        return _response(400, {
            "error": "A valid refund reason is required.",
            "simulation": True,
        })

    if amount is not None:
        if (
            isinstance(amount, bool)
            or not isinstance(amount, (int, float))
            or not math.isfinite(amount)
            or amount <= 0
            or amount > 1_000_000
        ):
            return _response(400, {
                "error": "Amount must be a positive finite number no greater than 1000000.",
                "simulation": True,
            })

    simulation_id = "SIM-REF-" + secrets.token_hex(4).upper()

    return _response(200, {
        "simulation": True,
        "refund_id": simulation_id,
        "order_id": order_id,
        "status": "SIMULATED_NOT_PROCESSED",
        "amount": amount,
        "reason": reason.strip(),
        "message": (
            "This is a demonstration only. No refund was submitted, "
            "approved, or processed. No money will be transferred."
        ),
        "created_at": datetime.now(timezone.utc).isoformat(),
    })


def _handle_check_refund_status(event: dict) -> dict:
    """Do not fabricate status when no persistent refund ledger exists."""
    refund_id = event.get("refund_id")

    if (
        not isinstance(refund_id, str)
        or not refund_id.strip()
        or len(refund_id) > 64
    ):
        return _response(400, {
            "error": "A valid refund_id is required.",
            "simulation": True,
        })

    return _response(200, {
        "simulation": True,
        "refund_id": refund_id,
        "status": "NOT_TRACKED",
        "message": (
            "This demonstration has no persistent refund ledger. "
            "The actual refund status cannot be verified."
        ),
    })


def _handle_get_return_label(event: dict) -> dict:
    """Never fabricate a carrier URL or claim a real label was generated."""
    order_id = event.get("order_id")

    if not _valid_order_id(order_id):
        return _response(400, {
            "error": "The order is invalid or unavailable in this demonstration.",
            "simulation": True,
        })

    return _response(200, {
        "simulation": True,
        "order_id": order_id,
        "status": "NOT_GENERATED",
        "label_url": None,
        "carrier": None,
        "message": (
            "No shipping provider is connected. "
            "A real return shipping label has not been generated."
        ),
    })


def lambda_handler(event, context):
    """AgentCore Gateway Lambda entry point."""
    if not isinstance(event, dict):
        return _response(400, {"error": "Invalid request payload."})

    tool = _resolve_tool_name(context)

    # Log only the tool name; do not log customer arguments or event contents.
    print(json.dumps({"event": "gateway_tool_invoked", "tool": tool}))

    if tool == "initiate_refund":
        return _handle_initiate_refund(event)

    if tool == "check_refund_status":
        return _handle_check_refund_status(event)

    if tool == "get_return_label":
        return _handle_get_return_label(event)

    return _response(400, {
        "error": "Unknown or missing Gateway tool name."
    })
