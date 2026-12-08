"""Small domain models used by FitTrack's SQLite service."""
from dataclasses import dataclass


@dataclass
class User:
    full_name: str
    email: str
    age: int
    gender: str
    fitness_goal: str
    height: float
    weight: float


@dataclass
class FitnessRoutine:
    user_id: int
    routine_name: str
    exercise_name: str
    description: str
    workout_type: str
    duration: int
    difficulty: str
    scheduled_day: str
    status: str = "Pending"


@dataclass
class WorkoutRecord:
    user_id: int
    workout_date: str
    exercise_name: str
    duration: int
    calories_burned: int
    notes: str = ""
    status: str = "Completed"
    routine_id: int | None = None


@dataclass
class MealRecord:
    user_id: int
    meal_date: str
    meal_type: str
    food_name: str
    weight_grams: float
    calories_per_100g: float
    total_calories: int


@dataclass
class CheatDayRecord:
    user_id: int
    event_date: str
    event_type: str
    reason: str
    video_name: str = ""
    video_mime: str = ""
    video_duration: float = 0.0
    video_data: bytes | None = None


@dataclass
class JournalEntry:
    user_id: int
    entry_date: str
    title: str
    mood: str
    thoughts: str
