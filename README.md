# FitTrack – Fitness Routine Tracker

FitTrack is a personal fitness routine, workout and meal tracker built with Python, Streamlit and SQLite. It gives one user a simple place to plan routines, record training and food portions, and see progress.

The interface uses a responsive black and rosé theme with crimson-to-magenta accents, dark metric cards, matching charts and high-contrast form controls.
OPEN THE WEBSITE: https://fitflow-2jmab8y56hynsfmyzhei6f.streamlit.app/

## Abstract and problem statement

Fitness plans, meal notes and workout history are often scattered across apps or memory. FitTrack keeps a profile, planned routines, daily food portions and completed/pending workout records together in a small relational database. Dashboard statistics and reports are calculated from saved records.

## Design Thinking

- **Empathize:** A fitness user needs a quick way to remember planned sessions and see personal progress.
- **Define:** Build a simple tracker with profile, routine and workout record management.
- **Ideate:** Use a dashboard, searchable routine list, date-filtered workout history and personal reports.
- **Prototype:** Streamlit provides forms, tables, metrics and charts in a Python-only interface.
- **Test:** Unit tests exercise database CRUD, constraints, relationships and input validators.
- <img width="1066" height="787" alt="image" src="https://github.com/user-attachments/assets/d2b67795-3abd-4b2a-9903-3205fb2b7b89" />


## Objectives and features

- Create, view, edit and delete profiles, routines and workout records.
- Define reusable Push, Pull and Legs templates once, with exercise lists, then choose the template and exercises performed on any workout date. Weekday scheduling is optional; existing duplicate routine names are grouped in the UI.
- Search routines by routine/exercise name and filter by type, difficulty and status.
- Filter workout records by date; mark records completed or pending.
- Log foods by date and meal, enter the consumed portion in grams, and see an estimated calorie total calculated from a built-in per-100-gram reference. Use a package label value for custom foods.
- Save treat meals or cheat days, plus dated journal entries with an optional mood.
- Attach an MP4/MOV reason video to each cheat day. FitTrack reads the actual file duration and accepts clips up to 45 seconds.
- Download an admin-ready PDF report with routines, workout details, food portions/calorie estimates, cheat-day notes, and journal entries for a chosen date range.
- See database-backed dashboard metrics, recent activity, weekly charts and completion reports.
- Keep the core app independent from third-party AI services. `services/ai_service.py` is a provider-neutral extension point; it makes no API calls.

## Technologies

Python 3.11+, Streamlit, SQLite/SQL, Pandas and Python `unittest`.

## Database design

`users` stores profile details. `fitness_routines.user_id`, `workout_records.user_id`, `meal_records.user_id`, `cheat_day_records.user_id` and `journal_entries.user_id` reference a user and cascade on profile deletion. `workout_records.routine_id` is nullable and becomes NULL if a routine is removed. Repeated routine names are grouped as one reusable template in the interface. Meal records save date, meal, food, weight, calorie reference and calculated total. Cheat-day records keep the reason text and uploaded video bytes in SQLite. Journal entries store date, mood, title and thoughts. SQLite foreign key checks are enabled on every connection. The local database file is `fittrack.db` and is ignored by Git.

## Project structure

```text
app.py                 Streamlit pages and UI
database.py            SQLite schema and parameterized CRUD queries
models.py              User, FitnessRoutine, WorkoutRecord and MealRecord data classes
utils/nutrition.py     Offline food calorie estimates and portion calculation
utils/video.py         MP4/MOV duration parsing and 45-second validation
services/pdf_report.py PDF report creation
utils/validation.py    Reusable form validation
services/ai_service.py Optional future AI provider boundary
tests/                 unittest coverage
.streamlit/config.toml  Theme and server settings
```

## Install and run

Use Python 3.11 or newer. From this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`. The first profile can be created from **My Profile**. Use the active profile selector in the sidebar when managing multiple profiles.

## CRUD and validation

Create, read, update and delete actions are implemented for profiles, routines and workout records. Meal entries can be added, reviewed by day and deleted. Destructive routine, workout and meal actions ask for an in-app confirmation. Profile deletion also removes that user's routines, workouts and meals. SQL uses placeholders rather than combining user input into query strings. Form validation checks required fields, email format, positive age/height/weight/duration/food weight, and nonnegative calories. SQLite constraints provide a second layer of validation.

Meal calories are estimates: `portion grams × kcal per 100 g ÷ 100`. Common foods use generic values in `utils/nutrition.py`; actual values vary with brands and preparation. For a packaged item, use its nutrition label's kcal per 100 g. Meal tracking works offline and does not require an API key.

Cheat-day clips must be MP4 or MOV and no longer than 45 seconds. The saved reminder is shown on a full-page pause screen before the rest of the app renders. The timer matches the clip duration; Streamlit's native player does not expose playback events to Python, so this does not detect whether the video was paused or skipped. The browser may autoplay the video muted; the viewer can turn sound on from the player. Uploaded video bytes are stored in the SQLite file, so database backups also contain those videos.

## Tests

Run `python -m unittest discover -s tests -v`. Tests cover profile/routine/workout/meal/cheat-day/journal database operations, data persistence, foreign key behavior, calorie calculations, video duration validation and PDF generation.

## Streamlit Community Cloud deployment

1. Create a GitHub repository and push this project yourself.
2. In Streamlit Community Cloud, choose **Create app**, select the repository and branch, and set `app.py` as the main file.
3. Deploy. `requirements.txt` contains the Python dependencies.

No secrets are needed for the current features. SQLite is convenient for local demonstrations, but Community Cloud's local filesystem can be reset during redeploys or environment replacement. For durable cloud data, replace the database connection layer with a hosted persistent database. Uploaded videos are stored in SQLite and may grow the database file. Do not commit `.streamlit/secrets.toml` or API keys.

## Future scope

The modular AI service can later connect to a selected provider such as Gemini or xAI using a secret supplied at deployment time. Persistent cloud storage and authentication can also be added if the project grows.

## Viva quick explanation

FitTrack is a Python and Streamlit fitness tracker backed by SQLite. A user profile owns reusable Push, Pull and Legs workout templates plus dated workout, meal, cheat-day and journal records. The user enters food portions in grams and selects a saved workout template and exercises performed for each session. There is no required weekday schedule. The `Database` class initializes the schema and performs parameterized SQL CRUD methods. Dataclasses represent the main entities, while validation helpers keep invalid values out of forms. The reports page builds a PDF from the profile's saved records. Foreign keys preserve relationships and provide predictable delete behavior.

### Common viva questions

**What is CRUD?** Create, Read, Update and Delete—the four operations used to manage stored records.

**Why SQLite?** It is a relational database included with Python, easy to demonstrate locally, and stores data in a persistent file.

**What is a foreign key?** A column that refers to a row in another table, keeping related records connected.

**Why parameterized SQL?** It safely passes values separately from SQL commands and reduces SQL injection risk.

**Where is OOP used?** `Database` groups database behavior, while `User`, `FitnessRoutine` and `WorkoutRecord` classes model app data.

**How are dashboard statistics calculated?** The app reads the selected user's records from SQLite and counts/sums actual saved values.

**What is a limitation of SQLite on cloud hosting?** The local database file may not survive environment resets, so long-term hosted use should use persistent storage.
