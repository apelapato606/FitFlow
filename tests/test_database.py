import tempfile
import unittest
from pathlib import Path
from database import Database
from models import User, FitnessRoutine, WorkoutRecord, MealRecord, CheatDayRecord, JournalEntry


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.db=Database(Path(self.tmp.name)/"test.db")
        self.uid=self.db.save_user(User("Alex Morgan","alex@example.com",21,"Prefer not to say","General fitness",170,65))

    def tearDown(self): self.tmp.cleanup()

    def test_profile_create_read_update_delete(self):
        self.assertEqual(self.db.user(self.uid)["full_name"],"Alex Morgan")
        self.db.save_user(User("Alex M","alex@example.com",22,"Prefer not to say","Build strength",171,66),self.uid)
        self.assertEqual(self.db.user(self.uid)["age"],22)
        self.assertEqual(self.db.delete_user(self.uid),1)
        self.assertIsNone(self.db.user(self.uid))

    def test_routine_and_record_crud_and_foreign_keys(self):
        routine=FitnessRoutine(self.uid,"Leg day","Squat","","Strength",30,"Beginner","Monday")
        rid=self.db.save_routine(routine)
        self.assertEqual(self.db.routines(self.uid)[0]["routine_name"],"Leg day")
        self.db.save_routine(FitnessRoutine(self.uid,"Leg day","Lunge","Updated","Strength",40,"Intermediate","Tuesday","Completed"),rid)
        self.assertEqual(self.db.routines(self.uid)[0]["exercise_name"],"Lunge")
        wid=self.db.save_record(WorkoutRecord(self.uid,"2026-12-08","Lunge",40,250,"","Completed",rid))
        self.assertEqual(self.db.records(self.uid)[0]["calories_burned"],250)
        self.db.delete_routine(rid)
        self.assertIsNone(self.db.records(self.uid)[0]["routine_id"])
        self.assertEqual(self.db.delete_record(wid),1)

    def test_duplicate_routine_names_are_grouped_as_one_reusable_template(self):
        self.db.save_routine(FitnessRoutine(self.uid,"Push","Bench press, Shoulder press","","Strength",45,"Intermediate","No fixed day"))
        self.db.save_routine(FitnessRoutine(self.uid," push ","Bench press, Shoulder press","","Strength",45,"Intermediate","Monday"))
        templates=self.db.routine_templates(self.uid)
        push=[r for r in templates if r["routine_name"].strip().casefold()=="push"]
        self.assertEqual(len(push),1)
        self.assertEqual(push[0]["duplicate_count"],2)

    def test_persistence(self):
        again=Database(self.db.db_path)
        self.assertEqual(again.user(self.uid)["email"],"alex@example.com")

    def test_invalid_database_values_are_rejected(self):
        with self.assertRaises(Exception):
            self.db.save_routine(FitnessRoutine(self.uid,"Bad","Run","","Cardio",0,"Beginner","Monday"))

    def test_meal_create_read_update_delete_and_daily_filter(self):
        first=MealRecord(self.uid,"2026-12-08","Breakfast","Banana",120,89,107)
        meal_id=self.db.save_meal(first)
        self.assertEqual(self.db.meals(self.uid,"2026-12-08")[0]["total_calories"],107)
        updated=MealRecord(self.uid,"2026-12-08","Snack","Apple",150,52,78)
        self.db.save_meal(updated,meal_id)
        self.assertEqual(self.db.meals(self.uid,"2026-12-08")[0]["food_name"],"Apple")
        self.assertEqual(self.db.meals(self.uid,"2026-12-07"),[])
        self.assertEqual(self.db.delete_meal(meal_id),1)
        self.assertEqual(self.db.meals(self.uid),[])

    def test_meals_are_deleted_with_profile(self):
        self.db.save_meal(MealRecord(self.uid,"2026-12-08","Lunch","Rice",100,130,130))
        self.db.delete_user(self.uid)
        self.assertEqual(self.db.meals(self.uid),[])

    def test_cheat_video_and_journal_records(self):
        entry=CheatDayRecord(self.uid,"2026-12-08","Cheat day","Taking a rest", "reason.mp4", "video/mp4", 12.5, b"video")
        cheat_id=self.db.save_cheat_entry(entry)
        saved=self.db.cheat_entry(cheat_id)
        self.assertEqual(saved["video_data"],b"video")
        self.assertEqual(saved["video_duration"],12.5)
        self.db.save_journal_entry(JournalEntry(self.uid,"2026-12-08","A good day","Happy","Walked after lunch."))
        self.assertEqual(self.db.journal_entries(self.uid)[0]["thoughts"],"Walked after lunch.")
        self.assertEqual(self.db.delete_cheat_entry(cheat_id),1)
        self.assertEqual(self.db.delete_journal_entry(self.db.journal_entries(self.uid)[0]["journal_id"]),1)

    def test_cheat_entries_and_journals_cascade_with_profile(self):
        self.db.save_cheat_entry(CheatDayRecord(self.uid,"2026-12-08","Cheat meal","Celebration"))
        self.db.save_journal_entry(JournalEntry(self.uid,"2026-12-08","Title","Calm","Thoughts"))
        self.db.delete_user(self.uid)
        self.assertEqual(self.db.cheat_entries(self.uid),[])
        self.assertEqual(self.db.journal_entries(self.uid),[])


if __name__ == "__main__": unittest.main()
