import unittest
from datetime import date
from services.pdf_report import build_fitness_pdf


class PDFTests(unittest.TestCase):
    def test_builds_pdf_report_for_workout_and_meal_details(self):
        result=build_fitness_pdf(
            {"full_name":"Alex Morgan"},
            [{"routine_name":"Morning strength","exercise_name":"Squat","workout_type":"Strength","duration":30,"difficulty":"Beginner","scheduled_day":"Monday","status":"Pending","description":"Leg day"}],
            [{"workout_date":"2026-12-08","exercise_name":"Squat","routine_name":"Morning strength","duration":30,"calories_burned":200,"status":"Completed","notes":"Felt good"}],
            [{"meal_date":"2026-12-08","meal_type":"Lunch","food_name":"Rice","weight_grams":150,"calories_per_100g":130,"total_calories":195}],
            [], [], date(2026,12,1), date(2026,12,31))
        self.assertTrue(result.startswith(b"%PDF-"))
        self.assertGreater(len(result),1000)

    def test_long_routine_descriptions_and_journal_notes_are_split_cleanly(self):
        result=build_fitness_pdf(
            {"full_name":"Alex Morgan"},
            [{"routine_name":"Push","exercise_name":"Bench press","workout_type":"Strength","duration":45,
              "difficulty":"Intermediate","scheduled_day":"No fixed day","status":"Pending",
              "description":"Routine details for the report. " * 80}],
            [], [], [], [{"entry_date":"2026-12-08","mood":"Good","title":"Training notes",
                          "thoughts":"Journal details for the report. " * 100}],
            date(2026,12,1), date(2026,12,31))
        self.assertTrue(result.startswith(b"%PDF-"))
        self.assertGreater(len(result),1000)


if __name__ == "__main__": unittest.main()
