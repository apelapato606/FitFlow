import unittest
from utils.validation import validate_profile, validate_workout


class ValidationTests(unittest.TestCase):
    def test_profile_validation(self):
        self.assertIsNone(validate_profile("Sam","sam@example.com",20,170,60))
        self.assertIsNotNone(validate_profile(" ","bad",20,170,60))
        self.assertIsNotNone(validate_profile("Sam","bad",20,170,60))

    def test_workout_validation(self):
        self.assertIsNone(validate_workout("Run",30,200))
        self.assertIsNotNone(validate_workout("",30,200))
        self.assertIsNotNone(validate_workout("Run",0,200))
        self.assertIsNotNone(validate_workout("Run",30,-1))


if __name__ == "__main__": unittest.main()
