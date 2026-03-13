import unittest

from app import calculator


class TestCalculator(unittest.TestCase):
    def test_add(self) -> None:
        self.assertEqual(calculator.add(2, 3), 5)

    def test_sub(self) -> None:
        self.assertEqual(calculator.sub(8, 2), 6)

    def test_mul(self) -> None:
        self.assertEqual(calculator.mul(4, 5), 20)

    def test_div(self) -> None:
        self.assertEqual(calculator.div(10, 2), 5)

    def test_div_by_zero(self) -> None:
        with self.assertRaises(ValueError):
            calculator.div(10, 0)


if __name__ == "__main__":
    unittest.main()
