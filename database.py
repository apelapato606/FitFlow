"""SQLite persistence layer. All queries are parameterized."""
from pathlib import Path
import sqlite3
from models import User, FitnessRoutine, WorkoutRecord, MealRecord, CheatDayRecord, JournalEntry


class Database:
    def __init__(self, db_path=None):
        self.db_path = str(db_path or Path(__file__).with_name("fittrack.db"))
        self.initialize()

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialize(self):
        with self.connect() as c:
            c.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT, full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE, age INTEGER NOT NULL CHECK(age > 0),
                gender TEXT NOT NULL, fitness_goal TEXT NOT NULL,
                height REAL NOT NULL CHECK(height > 0), weight REAL NOT NULL CHECK(weight > 0));
            CREATE TABLE IF NOT EXISTS fitness_routines (
                routine_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                routine_name TEXT NOT NULL, exercise_name TEXT NOT NULL, description TEXT,
                workout_type TEXT NOT NULL, duration INTEGER NOT NULL CHECK(duration > 0),
                difficulty TEXT NOT NULL, scheduled_day TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Completed')));
            CREATE TABLE IF NOT EXISTS workout_records (
                workout_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                routine_id INTEGER REFERENCES fitness_routines(routine_id) ON DELETE SET NULL,
                workout_date TEXT NOT NULL, exercise_name TEXT NOT NULL,
                duration INTEGER NOT NULL CHECK(duration > 0),
                calories_burned INTEGER NOT NULL CHECK(calories_burned >= 0), notes TEXT,
                status TEXT NOT NULL DEFAULT 'Completed' CHECK(status IN ('Pending','Completed')));
            CREATE TABLE IF NOT EXISTS meal_records (
                meal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                meal_date TEXT NOT NULL, meal_type TEXT NOT NULL,
                food_name TEXT NOT NULL, weight_grams REAL NOT NULL CHECK(weight_grams > 0),
                calories_per_100g REAL NOT NULL CHECK(calories_per_100g >= 0),
                total_calories INTEGER NOT NULL CHECK(total_calories >= 0));
            CREATE TABLE IF NOT EXISTS cheat_day_records (
                cheat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                event_date TEXT NOT NULL,
                event_type TEXT NOT NULL CHECK(event_type IN ('Cheat meal','Cheat day')),
                reason TEXT NOT NULL, video_name TEXT NOT NULL DEFAULT '',
                video_mime TEXT NOT NULL DEFAULT '', video_duration REAL NOT NULL DEFAULT 0,
                video_data BLOB);
            CREATE TABLE IF NOT EXISTS journal_entries (
                journal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
                entry_date TEXT NOT NULL, title TEXT NOT NULL, mood TEXT NOT NULL,
                thoughts TEXT NOT NULL);
            """)

    @staticmethod
    def _dict(row):
        return dict(row) if row else None

    def users(self):
        with self.connect() as c: return [dict(r) for r in c.execute("SELECT * FROM users ORDER BY full_name")]
    def user(self, user_id):
        with self.connect() as c: return self._dict(c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone())
    def save_user(self, user, user_id=None):
        values = (user.full_name, user.email, user.age, user.gender, user.fitness_goal, user.height, user.weight)
        with self.connect() as c:
            if user_id:
                c.execute("UPDATE users SET full_name=?,email=?,age=?,gender=?,fitness_goal=?,height=?,weight=? WHERE user_id=?", (*values,user_id))
                return user_id
            return c.execute("INSERT INTO users(full_name,email,age,gender,fitness_goal,height,weight) VALUES(?,?,?,?,?,?,?)", values).lastrowid
    def delete_user(self, user_id):
        with self.connect() as c: return c.execute("DELETE FROM users WHERE user_id=?",(user_id,)).rowcount
    def routines(self, user_id=None):
        sql="SELECT * FROM fitness_routines"; args=()
        if user_id: sql+=" WHERE user_id=?"; args=(user_id,)
        with self.connect() as c: return [dict(r) for r in c.execute(sql+" ORDER BY routine_id DESC",args)]
    def routine_templates(self, user_id=None):
        """Return one reusable template per profile/name, grouping old duplicates."""
        rows=self.routines(user_id)
        templates=[]; positions={}
        for row in rows:
            key=(row["user_id"],row["routine_name"].strip().casefold())
            if key in positions:
                templates[positions[key]]["duplicate_count"]+=1
            else:
                row["duplicate_count"]=1
                positions[key]=len(templates)
                templates.append(row)
        return templates
    def save_routine(self, routine, routine_id=None):
        vals=(routine.user_id,routine.routine_name,routine.exercise_name,routine.description,routine.workout_type,routine.duration,routine.difficulty,routine.scheduled_day,routine.status)
        with self.connect() as c:
            if routine_id:
                c.execute("UPDATE fitness_routines SET user_id=?,routine_name=?,exercise_name=?,description=?,workout_type=?,duration=?,difficulty=?,scheduled_day=?,status=? WHERE routine_id=?",(*vals,routine_id)); return routine_id
            return c.execute("INSERT INTO fitness_routines(user_id,routine_name,exercise_name,description,workout_type,duration,difficulty,scheduled_day,status) VALUES(?,?,?,?,?,?,?,?,?)",vals).lastrowid
    def delete_routine(self, routine_id):
        with self.connect() as c: return c.execute("DELETE FROM fitness_routines WHERE routine_id=?",(routine_id,)).rowcount
    def records(self, user_id=None):
        sql="SELECT w.*, r.routine_name FROM workout_records w LEFT JOIN fitness_routines r ON w.routine_id=r.routine_id"; args=()
        if user_id: sql+=" WHERE w.user_id=?"; args=(user_id,)
        with self.connect() as c: return [dict(r) for r in c.execute(sql+" ORDER BY workout_date DESC, workout_id DESC",args)]
    def save_record(self, record, workout_id=None):
        vals=(record.user_id,record.routine_id,record.workout_date,record.exercise_name,record.duration,record.calories_burned,record.notes,record.status)
        with self.connect() as c:
            if workout_id:
                c.execute("UPDATE workout_records SET user_id=?,routine_id=?,workout_date=?,exercise_name=?,duration=?,calories_burned=?,notes=?,status=? WHERE workout_id=?",(*vals,workout_id)); return workout_id
            return c.execute("INSERT INTO workout_records(user_id,routine_id,workout_date,exercise_name,duration,calories_burned,notes,status) VALUES(?,?,?,?,?,?,?,?)",vals).lastrowid
    def delete_record(self, workout_id):
        with self.connect() as c: return c.execute("DELETE FROM workout_records WHERE workout_id=?",(workout_id,)).rowcount
    def meals(self, user_id=None, meal_date=None):
        sql="SELECT * FROM meal_records WHERE 1=1"; args=[]
        if user_id is not None: sql+=" AND user_id=?"; args.append(user_id)
        if meal_date is not None: sql+=" AND meal_date=?"; args.append(meal_date)
        with self.connect() as c: return [dict(r) for r in c.execute(sql+" ORDER BY meal_date DESC, meal_id DESC",args)]
    def save_meal(self, meal, meal_id=None):
        vals=(meal.user_id,meal.meal_date,meal.meal_type,meal.food_name,meal.weight_grams,meal.calories_per_100g,meal.total_calories)
        with self.connect() as c:
            if meal_id:
                c.execute("UPDATE meal_records SET user_id=?,meal_date=?,meal_type=?,food_name=?,weight_grams=?,calories_per_100g=?,total_calories=? WHERE meal_id=?",(*vals,meal_id)); return meal_id
            return c.execute("INSERT INTO meal_records(user_id,meal_date,meal_type,food_name,weight_grams,calories_per_100g,total_calories) VALUES(?,?,?,?,?,?,?)",vals).lastrowid
    def delete_meal(self, meal_id):
        with self.connect() as c: return c.execute("DELETE FROM meal_records WHERE meal_id=?",(meal_id,)).rowcount
    def cheat_entries(self, user_id=None):
        sql="SELECT cheat_id,user_id,event_date,event_type,reason,video_name,video_mime,video_duration FROM cheat_day_records"; args=()
        if user_id is not None: sql+=" WHERE user_id=?"; args=(user_id,)
        with self.connect() as c: return [dict(r) for r in c.execute(sql+" ORDER BY event_date DESC, cheat_id DESC",args)]
    def cheat_entry(self, cheat_id):
        with self.connect() as c: return self._dict(c.execute("SELECT * FROM cheat_day_records WHERE cheat_id=?",(cheat_id,)).fetchone())
    def save_cheat_entry(self, entry, cheat_id=None):
        vals=(entry.user_id,entry.event_date,entry.event_type,entry.reason,entry.video_name,entry.video_mime,entry.video_duration,entry.video_data)
        with self.connect() as c:
            if cheat_id:
                c.execute("UPDATE cheat_day_records SET user_id=?,event_date=?,event_type=?,reason=?,video_name=?,video_mime=?,video_duration=?,video_data=? WHERE cheat_id=?",(*vals,cheat_id)); return cheat_id
            return c.execute("INSERT INTO cheat_day_records(user_id,event_date,event_type,reason,video_name,video_mime,video_duration,video_data) VALUES(?,?,?,?,?,?,?,?)",vals).lastrowid
    def delete_cheat_entry(self, cheat_id):
        with self.connect() as c: return c.execute("DELETE FROM cheat_day_records WHERE cheat_id=?",(cheat_id,)).rowcount
    def journal_entries(self, user_id=None):
        sql="SELECT * FROM journal_entries"; args=()
        if user_id is not None: sql+=" WHERE user_id=?"; args=(user_id,)
        with self.connect() as c: return [dict(r) for r in c.execute(sql+" ORDER BY entry_date DESC, journal_id DESC",args)]
    def save_journal_entry(self, entry, journal_id=None):
        vals=(entry.user_id,entry.entry_date,entry.title,entry.mood,entry.thoughts)
        with self.connect() as c:
            if journal_id:
                c.execute("UPDATE journal_entries SET user_id=?,entry_date=?,title=?,mood=?,thoughts=? WHERE journal_id=?",(*vals,journal_id)); return journal_id
            return c.execute("INSERT INTO journal_entries(user_id,entry_date,title,mood,thoughts) VALUES(?,?,?,?,?)",vals).lastrowid
    def delete_journal_entry(self, journal_id):
        with self.connect() as c: return c.execute("DELETE FROM journal_entries WHERE journal_id=?",(journal_id,)).rowcount
