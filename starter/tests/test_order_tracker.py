import json
import sys
import unittest

sys.path.insert(0, "lambda")

import order_tracker


def invoke(resource, params=None, method="GET"):
    event = {
        "resource": resource,
        "httpMethod": method,
        "pathParameters": params or {},
    }
    raw = order_tracker.lambda_handler(event, None)
    return raw["statusCode"], json.loads(raw["body"])


class OrderTrackerOwnershipTests(unittest.TestCase):

    def test_demo_customer_profile_is_accessible(self):
        status, body = invoke(
            "/customers/{customer_id}",
            {"customer_id": "CUST-123"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["name"], "Jane Smith")

    def test_other_customer_profile_is_not_disclosed(self):
        status, body = invoke(
            "/customers/{customer_id}",
            {"customer_id": "CUST-456"},
        )
        self.assertEqual(status, 404)
        self.assertEqual(body, {"error": "Resource not found"})

    def test_customer_orders_only_include_demo_customer(self):
        status, body = invoke(
            "/customers/{customer_id}/orders",
            {"customer_id": "CUST-123"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(
            {order["order_id"] for order in body["orders"]},
            {"ORD-001", "ORD-002"},
        )
        self.assertTrue(
            all(
                order["customer_id"] == "CUST-123"
                for order in body["orders"]
            )
        )

    def test_other_customer_orders_are_not_disclosed(self):
        status, body = invoke(
            "/customers/{customer_id}/orders",
            {"customer_id": "CUST-456"},
        )
        self.assertEqual(status, 404)
        self.assertEqual(body, {"error": "Resource not found"})

    def test_owned_order_is_accessible(self):
        status, body = invoke(
            "/orders/{order_id}",
            {"order_id": "ORD-001"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["customer_id"], "CUST-123")

    def test_foreign_order_is_not_disclosed(self):
        status, body = invoke(
            "/orders/{order_id}",
            {"order_id": "ORD-003"},
        )
        self.assertEqual(status, 404)
        self.assertEqual(body, {"error": "Resource not found"})

    def test_unknown_order_is_not_disclosed(self):
        status, body = invoke(
            "/orders/{order_id}",
            {"order_id": "ORD-999"},
        )
        self.assertEqual(status, 404)
        self.assertEqual(body, {"error": "Resource not found"})

    def test_customer_id_matching_is_case_insensitive(self):
        status, body = invoke(
            "/customers/{customer_id}",
            {"customer_id": "cust-123"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(body["name"], "Jane Smith")

    def test_invalid_path_parameters_are_rejected(self):
        status, body = invoke(
            "/customers/{customer_id}",
            {"customer_id": ["CUST-123"]},
        )
        self.assertEqual(status, 404)
        self.assertEqual(body, {"error": "Resource not found"})

    def test_non_get_method_is_rejected(self):
        status, body = invoke(
            "/orders/{order_id}",
            {"order_id": "ORD-001"},
            method="POST",
        )
        self.assertEqual(status, 405)
        self.assertIn("error", body)

    def test_unknown_route_is_rejected(self):
        status, body = invoke("/unknown")
        self.assertEqual(status, 400)
        self.assertIn("error", body)


if __name__ == "__main__":
    unittest.main(verbosity=2)
