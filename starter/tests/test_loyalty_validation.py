import json
import unittest

import main


class LoyaltyValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calculate = staticmethod(main.calculate_loyalty_discount.__wrapped__)

    def call_tool(self, **overrides):
        arguments = {
            "loyalty_points": 1000,
            "tier": "Gold",
            "order_total": 100.0,
            "product_category": "accessory",
        }
        arguments.update(overrides)
        return json.loads(self.calculate(**arguments))

    def assert_validation_error(self, **overrides):
        result = self.call_tool(**overrides)
        self.assertIn("error", result)
        self.assertIsInstance(result["error"], str)

    def test_boolean_loyalty_points_rejected(self):
        self.assert_validation_error(loyalty_points=True)

    def test_negative_loyalty_points_rejected(self):
        self.assert_validation_error(loyalty_points=-1)

    def test_boolean_order_total_rejected(self):
        self.assert_validation_error(order_total=True)

    def test_string_order_total_rejected(self):
        self.assert_validation_error(order_total="89.99")

    def test_non_numeric_order_total_rejected(self):
        self.assert_validation_error(order_total=None)

    def test_negative_order_total_rejected(self):
        self.assert_validation_error(order_total=-1.0)

    def test_infinite_order_total_rejected(self):
        self.assert_validation_error(order_total=float("inf"))

    def test_nan_order_total_rejected(self):
        self.assert_validation_error(order_total=float("nan"))

    def test_list_product_category_rejected(self):
        self.assert_validation_error(product_category=["accessory"])

    def test_dictionary_product_category_rejected(self):
        self.assert_validation_error(product_category={"category": "accessory"})

    def test_numeric_product_category_rejected(self):
        self.assert_validation_error(product_category=123)

    def test_invalid_tier_rejected(self):
        self.assert_validation_error(tier="Diamond")


if __name__ == "__main__":
    unittest.main()
