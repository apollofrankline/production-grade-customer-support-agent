"""
Order Tracking Lambda — single-customer demonstration mode.

Only DEMO_CUSTOMER_ID may access customer and order records.
This is a demonstration safeguard, not production authentication.
"""

import json
from datetime import datetime, timedelta


DEMO_CUSTOMER_ID = "CUST-123"


def _orders():
    """Return the mock order database."""
    return {
        "ORD-001": {
            "order_id": "ORD-001",
            "customer_id": "CUST-123",
            "status": "SHIPPED",
            "items": [
                {
                    "name": "Wireless Headphones Pro",
                    "qty": 1,
                    "price": 89.99,
                }
            ],
            "total": 89.99,
            "tracking_number": "TRK987654321",
            "carrier": "UPS",
            "estimated_delivery": (
                datetime.now() + timedelta(days=2)
            ).strftime("%Y-%m-%d"),
        },
        "ORD-002": {
            "order_id": "ORD-002",
            "customer_id": "CUST-123",
            "status": "DELIVERED",
            "items": [
                {
                    "name": "Kindle Paperwhite",
                    "qty": 1,
                    "price": 139.99,
                }
            ],
            "total": 139.99,
            "tracking_number": "TRK123456789",
            "carrier": "USPS",
            "delivered_date": (
                datetime.now() - timedelta(days=3)
            ).strftime("%Y-%m-%d"),
        },
        "ORD-003": {
            "order_id": "ORD-003",
            "customer_id": "CUST-456",
            "status": "PROCESSING",
            "items": [
                {"name": "Echo Dot 5th Gen", "qty": 2, "price": 49.99},
                {"name": "Smart Plug", "qty": 1, "price": 24.99},
            ],
            "total": 124.97,
            "estimated_delivery": (
                datetime.now() + timedelta(days=5)
            ).strftime("%Y-%m-%d"),
        },
    }


def _customers():
    """Return the mock customer database."""
    return {
        "CUST-123": {
            "name": "Jane Smith",
            "loyalty_points": 4250,
            "tier": "Gold",
        },
        "CUST-456": {
            "name": "Bob Johnson",
            "loyalty_points": 890,
            "tier": "Silver",
        },
    }


def _response(status_code: int, body: dict) -> dict:
    """Format an API Gateway Lambda proxy response."""
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


def _not_found():
    """Return a non-disclosing response for inaccessible records."""
    return _response(404, {"error": "Resource not found"})


def lambda_handler(event, context):
    """Handle customer and order lookup requests."""
    if not isinstance(event, dict):
        return _response(400, {"error": "Invalid request"})

    resource = event.get("resource", "")
    method = event.get("httpMethod", "GET")
    params = event.get("pathParameters") or {}

    if not isinstance(params, dict):
        return _response(400, {"error": "Invalid request"})

    # Log only route metadata. Never log customer or order identifiers.
    print("Order tracker invocation received")
    print(f"Request received: {method} {resource}")

    if method != "GET":
        return _response(405, {"error": "Method not allowed"})

    orders = _orders()
    customers = _customers()

    if resource == "/customers/{customer_id}":
        customer_id = params.get("customer_id", "")

        if (
            not isinstance(customer_id, str)
            or customer_id.upper() != DEMO_CUSTOMER_ID
        ):
            return _not_found()

        return _response(200, customers[DEMO_CUSTOMER_ID])

    if resource == "/customers/{customer_id}/orders":
        customer_id = params.get("customer_id", "")

        if (
            not isinstance(customer_id, str)
            or customer_id.upper() != DEMO_CUSTOMER_ID
        ):
            return _not_found()

        customer_orders = [
            order
            for order in orders.values()
            if order["customer_id"] == DEMO_CUSTOMER_ID
        ]

        return _response(
            200,
            {
                "customer_id": DEMO_CUSTOMER_ID,
                "orders": customer_orders,
            },
        )

    if resource == "/orders/{order_id}":
        order_id = params.get("order_id", "")

        if not isinstance(order_id, str):
            return _not_found()

        order = orders.get(order_id.upper())

        if (
            order is None
            or order.get("customer_id") != DEMO_CUSTOMER_ID
        ):
            return _not_found()

        return _response(200, order)

    return _response(400, {"error": "Unrecognised route"})


if __name__ == "__main__":
    print("This module is intended to run as an AWS Lambda handler.")
