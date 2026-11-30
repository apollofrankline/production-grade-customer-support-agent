import json
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, "lambda")

import refund_processor


def make_context(tool_name):
    return SimpleNamespace(
        client_context=SimpleNamespace(
            custom={
                "bedrockAgentCoreToolName":
                    f"refund-processor-target___{tool_name}"
            }
        )
    )


def invoke(tool_name, event):
    raw = refund_processor.lambda_handler(
        event,
        make_context(tool_name),
    )
    return raw["statusCode"], json.loads(raw["body"])


class RefundProcessorTests(unittest.TestCase):

    def test_refund_is_simulated_not_approved(self):
        status, body = invoke(
            "initiate_refund",
            {
                "order_id": "ORD-001",
                "reason": "Damaged item",
                "amount": 89.99,
            },
        )

        self.assertEqual(status, 200)
        self.assertTrue(body["simulation"])
        self.assertEqual(body["status"], "SIMULATED_NOT_PROCESSED")
        self.assertNotEqual(body["status"], "APPROVED")
        self.assertIn("No refund was submitted", body["message"])

    def test_refund_without_amount_is_still_simulation(self):
        status, body = invoke(
            "initiate_refund",
            {
                "order_id": "ORD-001",
                "reason": "Damaged item",
            },
        )

        self.assertEqual(status, 200)
        self.assertIsNone(body["amount"])
        self.assertEqual(body["status"], "SIMULATED_NOT_PROCESSED")

    def test_invalid_order_is_rejected(self):
        status, body = invoke(
            "initiate_refund",
            {
                "order_id": "",
                "reason": "Damaged item",
                "amount": 89.99,
            },
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_invalid_amounts_are_rejected(self):
        for amount in [-1, 0, float("nan"), float("inf"), True, "89.99"]:
            with self.subTest(amount=amount):
                status, body = invoke(
                    "initiate_refund",
                    {
                        "order_id": "ORD-001",
                        "reason": "Damaged item",
                        "amount": amount,
                    },
                )

                self.assertEqual(status, 400)
                self.assertIn("error", body)

    def test_empty_reason_is_rejected(self):
        status, body = invoke(
            "initiate_refund",
            {
                "order_id": "ORD-001",
                "reason": "   ",
            },
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_refund_status_is_not_fabricated(self):
        status, body = invoke(
            "check_refund_status",
            {"refund_id": "SIM-REF-12345678"},
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "NOT_TRACKED")
        self.assertTrue(body["simulation"])

    def test_invalid_refund_id_is_rejected(self):
        status, body = invoke(
            "check_refund_status",
            {"refund_id": ""},
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_return_label_is_not_fabricated(self):
        status, body = invoke(
            "get_return_label",
            {"order_id": "ORD-001"},
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "NOT_GENERATED")
        self.assertIsNone(body["label_url"])
        self.assertIsNone(body["carrier"])

    def test_invalid_return_order_is_rejected(self):
        status, body = invoke(
            "get_return_label",
            {"order_id": "INVALID"},
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_unknown_tool_is_rejected(self):
        status, body = invoke(
            "unknown_tool",
            {},
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_missing_tool_context_is_rejected(self):
        context = SimpleNamespace(client_context=None)

        raw = refund_processor.lambda_handler({}, context)

        self.assertEqual(raw["statusCode"], 400)
        self.assertIn("error", json.loads(raw["body"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)


class RefundProcessorOwnershipTests(unittest.TestCase):

    def test_foreign_order_refund_is_rejected(self):
        status, body = invoke(
            "initiate_refund",
            {
                "order_id": "ORD-003",
                "reason": "Damaged item",
                "amount": 124.97,
            },
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_unknown_order_refund_is_rejected(self):
        status, body = invoke(
            "initiate_refund",
            {
                "order_id": "ORD-999",
                "reason": "Damaged item",
                "amount": 50.00,
            },
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_foreign_order_return_label_is_rejected(self):
        status, body = invoke(
            "get_return_label",
            {"order_id": "ORD-003"},
        )

        self.assertEqual(status, 400)
        self.assertIn("error", body)

    def test_demo_order_ids_are_case_insensitive(self):
        status, body = invoke(
            "initiate_refund",
            {
                "order_id": "ord-001",
                "reason": "Damaged item",
                "amount": 89.99,
            },
        )

        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "SIMULATED_NOT_PROCESSED")
