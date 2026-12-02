import json
import unittest
from unittest.mock import MagicMock, patch

from botocore.exceptions import ClientError

import main


class LoyaltyCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calculate = staticmethod(
            main.calculate_loyalty_discount.__wrapped__
        )

    def calculate_with_fallback(self, **overrides):
        arguments = {
            "loyalty_points": 0,
            "tier": "Silver",
            "order_total": 100.0,
            "product_category": "standard",
        }
        arguments.update(overrides)

        denied_context = MagicMock()
        denied_context.__enter__.side_effect = ClientError(
            {
                "Error": {
                    "Code": "AccessDeniedException",
                    "Message": "Simulated permission denial",
                }
            },
            "StartCodeInterpreterSession",
        )
        denied_context.__exit__.return_value = False

        with patch("main.code_session", return_value=denied_context):
            result = self.calculate(**arguments)

        return json.loads(result)

    def test_silver_standard_purchase(self):
        result = self.calculate_with_fallback()

        self.assertEqual(result["final_total"], 100.0)
        self.assertEqual(result["tier_discount"], 0.0)
        self.assertEqual(result["points_earned"], 100)
        self.assertTrue(result["fallback_mode"])

    def test_gold_accessory_discount(self):
        result = self.calculate_with_fallback(
            tier="Gold",
            product_category="accessory",
        )

        self.assertEqual(result["tier_discount"], 10.0)
        self.assertEqual(result["final_total"], 90.0)
        self.assertEqual(result["points_earned"], 90)

    def test_gold_standard_purchase_gets_ten_percent_discount(self):
        result = self.calculate_with_fallback(
            tier="Gold",
            product_category="standard",
        )

        self.assertEqual(result["tier_discount"], 10.0)
        self.assertEqual(result["final_total"], 90.0)

    def test_platinum_fresh_purchase(self):
        result = self.calculate_with_fallback(
            tier="Platinum",
            product_category="fresh",
        )

        self.assertEqual(result["tier_discount"], 15.0)
        self.assertEqual(result["final_total"], 85.0)
        self.assertEqual(result["points_earned"], 425)

    def test_points_redemption_is_capped_at_half_order(self):
        result = self.calculate_with_fallback(
            loyalty_points=10000,
            tier="Platinum",
            order_total=100.0,
            product_category="standard",
        )

        self.assertEqual(result["points_redeemed"], 5000)
        self.assertEqual(result["redemption_amount"], 50.0)
        self.assertEqual(result["tier_discount"], 7.5)
        self.assertEqual(result["final_total"], 42.5)
        self.assertEqual(result["points_earned"], 42)
        self.assertEqual(result["remaining_points"], 5042)

    def test_zero_value_order(self):
        result = self.calculate_with_fallback(
            loyalty_points=1000,
            order_total=0.0,
        )

        self.assertEqual(result["points_redeemed"], 0)
        self.assertEqual(result["final_total"], 0.0)
        self.assertEqual(result["points_earned"], 0)
        self.assertEqual(result["remaining_points"], 1000)

    def test_points_must_be_redeemed_in_500_point_increments(self):
        result = self.calculate_with_fallback(
            loyalty_points=499,
            order_total=100.0,
        )

        self.assertEqual(result["points_redeemed"], 0)
        self.assertEqual(result["redemption_amount"], 0.0)

    def test_device_purchase_earns_double_points(self):
        result = self.calculate_with_fallback(
            product_category="device",
            order_total=100.0,
        )

        self.assertEqual(result["points_earned"], 200)

    def test_fresh_purchase_earns_five_points_per_dollar(self):
        result = self.calculate_with_fallback(
            product_category="fresh",
            order_total=100.0,
        )

        self.assertEqual(result["points_earned"], 500)


    def test_silver_discount_percentage_is_zero(self):
        result = self.calculate_with_fallback(tier="Silver")
        self.assertEqual(result["tier_discount_pct"], 0.0)

    def test_gold_discount_percentage_is_ten(self):
        result = self.calculate_with_fallback(tier="Gold")
        self.assertEqual(result["tier_discount_pct"], 10.0)

    def test_platinum_discount_percentage_is_fifteen(self):
        result = self.calculate_with_fallback(tier="Platinum")
        self.assertEqual(result["tier_discount_pct"], 15.0)


if __name__ == "__main__":
    unittest.main()
