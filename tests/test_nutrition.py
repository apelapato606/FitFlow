import unittest
from utils.nutrition import calculate_calories, validate_meal


class NutritionTests(unittest.TestCase):
    def test_calorie_total_scales_by_weight(self):
        self.assertEqual(calculate_calories(150, 52), 78)
        self.assertEqual(calculate_calories(100, 130), 130)

    def test_invalid_portions_are_rejected(self):
        with self.assertRaises(ValueError): calculate_calories(0, 100)
        with self.assertRaises(ValueError): calculate_calories(100, -1)
        self.assertIsNotNone(validate_meal(" ", 100, 50))
        self.assertIsNotNone(validate_meal("Rice", 0, 130))
        self.assertIsNone(validate_meal("Rice", 125, 130))


if __name__ == "__main__": unittest.main()
