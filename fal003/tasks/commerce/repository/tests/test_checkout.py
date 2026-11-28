import unittest

from commerce.pricing import calculate_discount
from commerce.shipping import calculate_shipping
from commerce.checkout import calculate_checkout


class CommerceTests(unittest.TestCase):

    def test_discount_cap(self):

        self.assertEqual(
            calculate_discount(200, 20, 25),
            25
        )

    def test_discount_below_cap(self):

        self.assertEqual(
            calculate_discount(100, 10, 25),
            10
        )

    def test_shipping_threshold(self):

        self.assertEqual(
            calculate_shipping(100, 10, 100),
            0
        )

    def test_shipping_below_threshold(self):

        self.assertEqual(
            calculate_shipping(80, 10, 100),
            10
        )

    def test_discounted_shipping_eligibility(self):

        result = calculate_checkout(
            110,
            20,
            100,
            10,
            100,
            0
        )

        self.assertEqual(
            result["shipping"],
            10
        )

    def test_shipping_not_taxable(self):

        result = calculate_checkout(
            80,
            0,
            25,
            10,
            100,
            10
        )

        self.assertEqual(
            result["tax"],
            8
        )

    def test_integrated_checkout(self):

        result = calculate_checkout(
            200,
            20,
            25,
            10,
            180,
            10
        )

        self.assertEqual(result, {
            "subtotal": 175.0,
            "shipping": 10.0,
            "tax": 17.5,
            "total": 202.5
        })


if __name__ == "__main__":
    unittest.main()
