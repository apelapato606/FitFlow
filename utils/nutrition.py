"""Simple offline calorie estimates per 100 grams for common foods."""

# Generic estimates only: actual values vary with brands, recipes and cooking.
FOOD_CALORIES_PER_100G = {
    "Apple": 52, "Banana": 89, "Orange": 47, "Grapes": 69,
    "Cooked white rice": 130, "Cooked brown rice": 123,
    "Cooked oats/porridge": 71, "Whole wheat roti/chapati": 297,
    "Whole wheat bread": 247, "Cooked pasta": 158,
    "Cooked chicken breast": 165, "Cooked egg": 155,
    "Paneer": 265, "Tofu": 144, "Cooked lentils/dal": 116,
    "Cooked chickpeas": 164, "Cooked potato": 87,
    "Broccoli": 35, "Cucumber": 15, "Tomato": 18,
    "Plain whole milk": 61, "Plain yogurt/curd": 61,
    "Almonds": 579, "Peanut butter": 588,
}


def calculate_calories(weight_grams, calories_per_100g):
    """Scale a per-100g estimate to the amount actually consumed."""
    if weight_grams <= 0:
        raise ValueError("Food weight must be greater than zero.")
    if calories_per_100g < 0:
        raise ValueError("Calories per 100 grams cannot be negative.")
    return round(weight_grams * calories_per_100g / 100)


def validate_meal(food_name, weight_grams, calories_per_100g):
    if not food_name.strip():
        return "Enter or select a food item."
    if weight_grams <= 0:
        return "Food weight must be greater than zero grams."
    if calories_per_100g < 0:
        return "Calories per 100 grams cannot be negative."
    return None
