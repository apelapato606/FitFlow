import re

def validate_profile(name, email, age, height, weight):
    if not name.strip(): return "Full name is required."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()): return "Enter a valid email address."
    if age < 13: return "Age must be at least 13."
    if height <= 0 or weight <= 0: return "Height and weight must be greater than zero."
    return None

def validate_workout(exercise, duration, calories):
    if not exercise.strip(): return "Exercise name is required."
    if duration <= 0: return "Duration must be greater than zero."
    if calories < 0: return "Calories cannot be negative."
    return None
