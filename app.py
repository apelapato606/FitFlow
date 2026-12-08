"""FitTrack — a beginner-friendly fitness routine tracker built with Streamlit."""
from datetime import date, timedelta
import logging
import math
import time
import pandas as pd
import streamlit as st
from database import Database
from models import User, FitnessRoutine, WorkoutRecord, MealRecord, CheatDayRecord, JournalEntry
from services.pdf_report import build_fitness_pdf
from utils.validation import validate_profile, validate_workout
from utils.nutrition import FOOD_CALORIES_PER_100G, calculate_calories, validate_meal
from utils.video import MAX_CHEAT_VIDEO_SECONDS, video_duration_seconds, validate_video_duration

st.set_page_config(page_title="FitTrack | Fitness Routine Tracker", page_icon="🏋️", layout="wide")
DB = Database()

st.markdown("""<style>
:root{color-scheme:dark;--ft-bg:#080808;--ft-panel:#151515;--ft-panel-2:#1c1c1f;--ft-pink:#E6005C;--ft-red:#B00035;--ft-magenta:#FF2D8D;--ft-white:#F5F5F5;--ft-muted:#B8B8B8;--ft-line:#3b202b}
html,body,[class*="css"]{font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.stApp,[data-testid="stAppViewContainer"],section.main{background:var(--ft-bg);color:var(--ft-white)}
.block-container{padding:2rem clamp(1rem,4vw,3rem) 3rem;max-width:1480px}
[data-testid="stHeader"]{background:rgba(8,8,8,.88)}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#111 0%,#151515 65%,#1a0b11 100%);border-right:1px solid #3c1424}
[data-testid="stSidebar"] *{color:var(--ft-white)}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:var(--ft-muted)}
[data-testid="stSidebar"] [role="radiogroup"]{gap:.25rem}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:.55rem .7rem;border-radius:10px;transition:background .18s ease,color .18s ease}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#32101e}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(100deg,#5c0928,#28101a);box-shadow:inset 3px 0 var(--ft-magenta)}
[data-testid="stSidebar"] [data-baseweb="select"] *{color:#f5f5f5!important}
[data-testid="stSidebar"] [data-baseweb="select"]>div{background:#202024;border-color:#49303a}
.hero{position:relative;overflow:hidden;background:linear-gradient(115deg,#171114 0%,#300718 48%,#58001f 100%);padding:clamp(1.4rem,3vw,2.25rem);border:1px solid #85203f;border-radius:22px;color:var(--ft-white);margin:0 0 1.6rem;box-shadow:0 12px 38px #e6005c1c,inset 0 1px #ffffff12}
.hero:after{content:"";position:absolute;width:260px;height:260px;right:-95px;top:-170px;border-radius:50%;background:#ff2d8d33;filter:blur(42px);pointer-events:none}
.hero h1{font-size:clamp(1.8rem,4vw,2.5rem);font-weight:750;letter-spacing:-.04em;margin:0 0 .4rem;color:#fff}.hero p{margin:0;color:#e0bdca;font-size:1rem;max-width:850px}
h1,h2,h3,h4{color:var(--ft-white);letter-spacing:-.025em}h2,h3{margin-top:1.5rem}
p,li,label,.stMarkdown{color:var(--ft-white)}small,.stCaption,[data-testid="stCaptionContainer"]{color:var(--ft-muted)!important}
[data-testid="stMetric"]{background:linear-gradient(145deg,#191719,#121212);padding:1.15rem 1.25rem;border:1px solid #45202e;border-radius:17px;box-shadow:0 8px 26px #0008,inset 0 1px #ffffff09;transition:transform .18s ease,border-color .18s ease,box-shadow .18s ease}
[data-testid="stMetric"]:hover{transform:translateY(-2px);border-color:#aa2454;box-shadow:0 10px 30px #e6005c20}
[data-testid="stMetricLabel"]{color:#d1bfc6!important}[data-testid="stMetricValue"]{color:#fff!important;font-weight:750}[data-testid="stMetricDelta"]{color:#ff78aa!important}
div[data-testid="stForm"]{background:linear-gradient(145deg,#171617,#121212);border:1px solid #3c2630;padding:1.15rem;border-radius:18px;box-shadow:0 8px 26px #0006}
[data-testid="stExpander"]{background:#121212;border:1px solid #38212b;border-radius:15px;overflow:hidden;margin:.55rem 0;transition:border-color .18s ease,box-shadow .18s ease}
[data-testid="stExpander"]:hover{border-color:#7d2342;box-shadow:0 5px 20px #e6005c12}
[data-testid="stExpander"] summary{color:#fff}
button[kind="primary"],[data-testid="stFormSubmitButton"] button{background:linear-gradient(105deg,#B00035,#E6005C 65%,#FF2D8D);color:#fff;border:1px solid #ff5a9b;border-radius:11px;font-weight:700;box-shadow:0 5px 18px #e6005c2b;transition:transform .16s ease,filter .16s ease,box-shadow .16s ease}
button[kind="primary"]:hover,[data-testid="stFormSubmitButton"] button:hover{filter:brightness(1.12);transform:translateY(-1px);box-shadow:0 8px 24px #e6005c55}
button[kind="secondary"]{background:#202024;color:#f5f5f5;border:1px solid #49303a;border-radius:10px;transition:border-color .16s ease,background .16s ease}
button[kind="secondary"]:hover{border-color:#e6005c;background:#2a171f;color:#fff}
[data-baseweb="input"]>div,[data-baseweb="textarea"]>div,[data-baseweb="select"]>div,[data-testid="stDateInput"] input,[data-testid="stNumberInput"] input{background:#202024!important;border:1px solid #49303a!important;border-radius:10px!important;color:#f5f5f5!important}
[data-baseweb="input"] input,[data-baseweb="textarea"] textarea,[data-baseweb="select"] *,[data-testid="stDateInput"] input,[data-testid="stNumberInput"] input{color:#f5f5f5!important}
[data-baseweb="input"]>div:focus-within,[data-baseweb="textarea"]>div:focus-within,[data-baseweb="select"]>div:focus-within{border-color:#e6005c!important;box-shadow:0 0 0 2px #e6005c33!important}
[data-baseweb="popover"]{background:#1b1b1e!important;color:#fff!important}
[role="listbox"],[role="option"]{background:#1b1b1e!important;color:#fff!important}
[data-baseweb="tag"]{background:#79002f!important;color:#fff!important}
[data-testid="stTabs"] [role="tablist"]{gap:.35rem;border-bottom:1px solid #40202d}
[data-testid="stTabs"] button[role="tab"]{color:#c5b8bd;border-radius:10px 10px 0 0}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"]{color:#ff6ba4;border-bottom:2px solid #ff2d8d}
[data-testid="stDataFrame"],[data-testid="stTable"]{background:#151515;border:1px solid #3b2630;border-radius:13px;overflow:hidden}
[data-testid="stAlert"]{background:#1b1418;border:1px solid #6c2340;border-radius:12px;color:#f5f5f5}
[data-testid="stProgressBar"]>div>div{background:linear-gradient(90deg,#B00035,#E6005C,#FF2D8D)}
hr{border-color:#38232c}
@media(max-width:760px){.block-container{padding:1rem .8rem 2rem}.hero{border-radius:16px;padding:1.25rem;margin-bottom:1.1rem}[data-testid="stMetric"]{padding:.9rem;border-radius:14px}div[data-testid="stForm"]{padding:.8rem}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
</style>""", unsafe_allow_html=True)

def active_user():
    users = DB.users()
    if not users: return None
    chosen = st.session_state.get("profile_choice", users[0]["user_id"])
    if chosen not in [u["user_id"] for u in users]: chosen = users[0]["user_id"]
    return DB.user(chosen)

def set_flash(kind, message):
    st.session_state.flash = (kind, message)

def toast_flash():
    if "flash" in st.session_state:
        kind, message = st.session_state.pop("flash")
        getattr(st, kind)(message)

st.sidebar.markdown("# 🏋️ FitTrack")
st.sidebar.caption("FITNESS ROUTINE TRACKER")
users = DB.users()
if users:
    names = {u["user_id"]: f"{u['full_name']}" for u in users}
    current = st.session_state.get("profile_choice", users[0]["user_id"])
    st.sidebar.selectbox("Active profile", list(names), format_func=lambda uid:names[uid], key="profile_choice", index=list(names).index(current) if current in names else 0)
page = st.sidebar.radio("WORKSPACE", ["Dashboard","My Profile","Fitness Routines","Workout Records","Meals & Calories","Cheat Meals & Days","Journal","Reports"], label_visibility="visible")
st.sidebar.divider()
st.sidebar.caption("Your routine. Your progress.")
toast_flash()
user = active_user()

def heading(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)

def metric_row(items):
    cols=st.columns(len(items))
    for col,(label,value,delta) in zip(cols,items): col.metric(label,value,delta)

def show_cheat_day_video_gate():
    """Keep the app behind a timed video review screen for a saved cheat day."""
    record=DB.cheat_entry(st.session_state.cheat_gate_id)
    if not record or not record["video_data"]:
        st.session_state.pop("cheat_gate_id",None)
        return
    duration=min(float(record["video_duration"]),MAX_CHEAT_VIDEO_SECONDS)
    st.markdown("## 🎬 Your cheat-day reminder")
    st.write("Watch the short reason video you saved before continuing.")
    # Muted autoplay is permitted by common browsers; the player lets users unmute it.
    st.video(record["video_data"],format=record["video_mime"] or "video/mp4",autoplay=True,muted=True,end_time=duration)
    st.caption(f"Saved clip: {record['video_name']} · {duration:g} seconds maximum")
    st.info("The video starts muted so browsers can autoplay it. Turn on sound in the player if you want to hear your recording.")
    gate_started=st.session_state.get("cheat_gate_started",time.time())
    gate_signature=st.session_state.get("cheat_gate_signature","")

    @st.fragment(run_every=1)
    def wait_for_video_time():
        remaining=max(0,math.ceil(gate_started+duration-time.time()))
        if remaining:
            st.progress(min(1.0,(duration-remaining)/duration),text=f"Continue in {remaining} seconds")
        else:
            st.success("Review time complete.")
            if st.button("Continue to FitTrack",type="primary",key="finish_cheat_video"):
                st.session_state.cheat_reviewed_signature=gate_signature
                st.session_state.pop("cheat_gate_id",None)
                st.session_state.pop("cheat_gate_started",None)
                st.session_state.pop("cheat_gate_signature",None)
                st.rerun()
    wait_for_video_time()
    st.stop()

# This gate is rendered before the sidebar, so app navigation is unavailable while it is active.
if st.session_state.get("cheat_gate_id"):
    show_cheat_day_video_gate()

if page == "Dashboard":
    heading(f"Welcome{', '+user['full_name'].split()[0] if user else ''} 👋", "Build consistency, one workout at a time.")
    if not user:
        st.info("Create your profile to get started.")
        if st.button("Create my profile", type="primary"):
            st.session_state.page_hint="My Profile"; st.rerun()
    else:
        rs=DB.routine_templates(user["user_id"]); ws=DB.records(user["user_id"])
        done=sum(w["status"]=="Completed" for w in ws); pending=sum(w["status"]=="Pending" for w in ws)
        metric_row([("Fitness routines",len(rs),None),("Workout records",len(ws),None),("Completed",done,None),("Pending",pending,None)])
        today=date.today().isoformat()
        today_meals=DB.meals(user["user_id"],today)
        today_workouts=[w for w in ws if w["workout_date"]==today and w["status"]=="Completed"]
        st.subheader("Today's nutrition & movement")
        metric_row([("Calories consumed",f"{sum(m['total_calories'] for m in today_meals):,} kcal",f"{len(today_meals)} food items"),
                    ("Workouts logged",len(today_workouts),f"{sum(w['duration'] for w in today_workouts)} minutes")])
        left,right=st.columns([1.5,1])
        with left:
            st.subheader("Weekly activity")
            start=date.today()-timedelta(days=6)
            day_counts={ (start+timedelta(days=i)).isoformat():0 for i in range(7)}
            for w in ws:
                if w["workout_date"] in day_counts and w["status"]=="Completed": day_counts[w["workout_date"]]+=1
            df=pd.DataFrame({"Date":[date.fromisoformat(d).strftime("%a") for d in day_counts],"Completed workouts":list(day_counts.values())})
            st.bar_chart(df.set_index("Date"), color="#FF2D8D", height=250)
        with right:
            st.subheader("Completion summary")
            pct=round(done/len(ws)*100) if ws else 0
            st.progress(pct/100, text=f"{pct}% completed")
            st.caption(f"{done} completed · {pending} pending workouts")
            st.subheader("Your goal")
            st.write(user["fitness_goal"])
        st.subheader("Recent activity")
        if ws: st.dataframe(pd.DataFrame(ws[:5])[ ["workout_date","exercise_name","duration","calories_burned","status"] ], use_container_width=True, hide_index=True)
        else: st.info("No workout activity yet. Log your first session from Workout Records.")

elif page == "My Profile":
    heading("My Profile", "Manage the personal details that power your dashboard.")
    if user:
        st.subheader("Profile overview")
        metric_row([("Age",f"{user['age']} years",None),("Height",f"{user['height']} cm",None),("Weight",f"{user['weight']} kg",None)])
    with st.form("profile_form"):
        st.subheader("Profile details")
        c1,c2=st.columns(2)
        name=c1.text_input("Full name",value=user["full_name"] if user else "")
        email=c2.text_input("Email",value=user["email"] if user else "")
        age=c1.number_input("Age",13,110,int(user["age"]) if user else 18)
        gender=c2.selectbox("Gender",["Prefer not to say","Female","Male","Non-binary"],index=["Prefer not to say","Female","Male","Non-binary"].index(user["gender"]) if user and user["gender"] in ["Prefer not to say","Female","Male","Non-binary"] else 0)
        goal=c1.selectbox("Fitness goal",["Build strength","Improve endurance","Lose weight","Stay active","Build flexibility","General fitness"],index=["Build strength","Improve endurance","Lose weight","Stay active","Build flexibility","General fitness"].index(user["fitness_goal"]) if user and user["fitness_goal"] in ["Build strength","Improve endurance","Lose weight","Stay active","Build flexibility","General fitness"] else 0)
        height=c2.number_input("Height (cm)",min_value=50.0,max_value=260.0,value=float(user["height"]) if user else 170.0)
        weight=c1.number_input("Weight (kg)",min_value=20.0,max_value=350.0,value=float(user["weight"]) if user else 65.0)
        saved=st.form_submit_button("Save profile",type="primary")
    if saved:
        error=validate_profile(name,email,age,height,weight)
        try:
            if error: st.error(error)
            else:
                uid=DB.save_user(User(name.strip(),email.strip(),age,gender,goal,height,weight),user["user_id"] if user else None)
                set_flash("success","Profile saved successfully."); st.rerun()
        except Exception as e: st.error(f"Could not save profile. Check that the email is not already in use. ({e})")
    if user:
        with st.expander("Delete this profile"):
            st.warning("Deleting this profile also deletes its routines and workout records.")
            confirm=st.checkbox("I understand and want to delete this profile")
            if st.button("Delete profile",disabled=not confirm):
                DB.delete_user(user["user_id"]); set_flash("success","Profile deleted."); st.rerun()

elif page == "Fitness Routines":
    heading("Workout Templates", "Create Push, Pull and Legs once. Choose the template on any day you train.")
    if not user: st.info("Create a profile first to manage routines.")
    else:
        templates=DB.routine_templates(user["user_id"])
        st.info("Templates are reusable. Add one Push, one Pull and one Legs workout, then select whichever you do when logging a session. Scheduled days are optional; choose No fixed day if your week changes.")
        with st.expander("＋ Create a workout template",expanded=not templates):
            with st.form("routine_add"):
                a,b=st.columns(2)
                split=a.selectbox("Workout split",["Push","Pull","Legs","Custom"])
                custom_name=b.text_input("Custom template name (used for Custom)",placeholder="e.g. Upper body")
                rname=custom_name.strip() if split=="Custom" else split
                exercise=b.text_input("Exercises (separate with commas) *",placeholder="Bench press, shoulder press, triceps pushdown")
                desc=a.text_area("Description"); workout_type=b.selectbox("Workout type",["Strength","Cardio","Flexibility","Balance","Sports","Other"])
                duration=a.number_input("Duration (minutes)",min_value=1,max_value=600,value=30); difficulty=b.selectbox("Difficulty",["Beginner","Intermediate","Advanced"])
                day=a.selectbox("Preferred day (optional)",["No fixed day","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]); status=b.selectbox("Template status",["Pending","Completed"])
                if st.form_submit_button("Create template",type="primary"):
                    duplicate=any(r["routine_name"].strip().casefold()==rname.strip().casefold() for r in templates)
                    if not rname.strip() or not exercise.strip(): st.error("Template name and exercises are required.")
                    elif duplicate: st.warning("A template with that name already exists. Edit the existing template and reuse it when logging workouts.")
                    else:
                        DB.save_routine(FitnessRoutine(user["user_id"],rname.strip(),exercise.strip(),desc,workout_type,duration,difficulty,day,status)); set_flash("success","Workout template created."); st.rerun()
        rs=DB.routine_templates(user["user_id"])
        q=st.text_input("Search templates or exercises",placeholder="Try ‘push’ or ‘squat’")
        f1,f2,f3=st.columns(3); types=["All"]+sorted({r["workout_type"] for r in rs}); diffs=["All"]+sorted({r["difficulty"] for r in rs}); statuses=["All","Pending","Completed"]
        ft=f1.selectbox("Workout type",types); fd=f2.selectbox("Difficulty",diffs); fs=f3.selectbox("Status",statuses)
        filtered=[r for r in rs if (not q or q.lower() in (r["routine_name"]+" "+r["exercise_name"]).lower()) and (ft=="All" or r["workout_type"]==ft) and (fd=="All" or r["difficulty"]==fd) and (fs=="All" or r["status"]==fs)]
        if st.button("Reset filters"): st.rerun()
        st.caption(f"Showing {len(filtered)} reusable templates · {sum(r['duplicate_count']-1 for r in rs)} older duplicate entries grouped")
        for r in filtered:
            day_label="Any day" if r["scheduled_day"] in ("No fixed day","Flexible") else r["scheduled_day"]
            duplicates=f" · {r['duplicate_count']} older entries grouped" if r["duplicate_count"]>1 else ""
            with st.expander(f"{'✅' if r['status']=='Completed' else '○'}  {r['routine_name']}  ·  {day_label}{duplicates}"):
                st.write(f"**Exercises:** {r['exercise_name']}")
                st.write(f"**Type:** {r['workout_type']} · **Level:** {r['difficulty']} · **Typical duration:** {r['duration']} min")
                if r["description"]: st.caption(r["description"])
                with st.form(f"edit_routine_{r['routine_id']}"):
                    x,y=st.columns(2); en=x.text_input("Routine name",r["routine_name"]); ee=y.text_input("Exercise",r["exercise_name"])
                    ed=x.text_area("Description",r["description"] or ""); et=y.selectbox("Type",["Strength","Cardio","Flexibility","Balance","Sports","Other"],index=["Strength","Cardio","Flexibility","Balance","Sports","Other"].index(r["workout_type"]) if r["workout_type"] in ["Strength","Cardio","Flexibility","Balance","Sports","Other"] else 0)
                    dur=x.number_input("Minutes",1,600,int(r["duration"])); diff=y.selectbox("Difficulty",["Beginner","Intermediate","Advanced"],index=["Beginner","Intermediate","Advanced"].index(r["difficulty"]))
                    days=["No fixed day","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
                    existing_day=r["scheduled_day"] if r["scheduled_day"] in days else "No fixed day"
                    sched=x.selectbox("Preferred day (optional)",days,index=days.index(existing_day)); stat=y.selectbox("Template status",statuses[1:],index=statuses[1:].index(r["status"]))
                    c1,c2=st.columns(2); update=c1.form_submit_button("Save changes"); delete=c2.form_submit_button("Delete routine")
                    if update:
                        if en.strip() and ee.strip(): DB.save_routine(FitnessRoutine(user["user_id"],en,ee,ed,et,dur,diff,sched,stat),r["routine_id"]); set_flash("success","Routine updated."); st.rerun()
                        else: st.error("Routine and exercise names are required.")
                    if delete:
                        st.session_state.confirm_delete_routine=r["routine_id"]; st.rerun()
                if st.session_state.get("confirm_delete_routine")==r["routine_id"]:
                    st.warning("Delete this routine? Linked workout history will be kept.")
                    c1,c2=st.columns(2)
                    if c1.button("Confirm delete",key=f"confirm_r_{r['routine_id']}"): DB.delete_routine(r["routine_id"]); st.session_state.pop("confirm_delete_routine",None); set_flash("success","Routine deleted."); st.rerun()
                    if c2.button("Cancel",key=f"cancel_r_{r['routine_id']}"): st.session_state.pop("confirm_delete_routine",None); st.rerun()
        if not filtered: st.info("No matching routines. Add one above or reset the search and filters.")

elif page == "Workout Records":
    heading("Workout Records", "Log each session and keep your training history in one place.")
    if not user: st.info("Create a profile first to log workouts.")
    else:
        routines=DB.routine_templates(user["user_id"])
        with st.expander("＋ Log a workout",expanded=not DB.records(user["user_id"])):
            link=st.selectbox("Choose your workout template (optional)",[None]+routines,key="record_routine_choice",format_func=lambda r:"Choose a workout" if r is None else r["routine_name"])
            with st.form("record_add"):
                x,y=st.columns(2)
                template_exercises=[item.strip() for item in link["exercise_name"].replace("\n",",").split(",") if item.strip()] if link else []
                if link:
                    performed=y.multiselect("Choose exercises you did today",template_exercises,help="Select only the exercises you completed in this session.")
                    extra=y.text_input("Other exercise (optional)")
                    exercise=", ".join(performed+([extra.strip()] if extra.strip() else []))
                else:
                    exercise=y.text_input("Exercise name *")
                workout_date=x.date_input("Workout date",value=date.today()); duration=y.number_input("Duration (minutes)",1,600,30)
                calories=x.number_input("Calories burned",0,10000,200); status=y.selectbox("Status",["Completed","Pending"]); notes=x.text_area("Notes")
                if st.form_submit_button("Save workout",type="primary"):
                    error=validate_workout(exercise,duration,calories)
                    if error: st.error(error)
                    else: DB.save_record(WorkoutRecord(user["user_id"],workout_date.isoformat(),exercise.strip(),duration,calories,notes,status,link["routine_id"] if link else None)); set_flash("success","Workout record saved."); st.rerun()
        records=DB.records(user["user_id"]); f1,f2=st.columns(2); start=f1.date_input("From date",value=date.today()-timedelta(days=30),key="record_start"); end=f2.date_input("To date",value=date.today(),key="record_end")
        filtered=[w for w in records if start.isoformat()<=w["workout_date"]<=end.isoformat()]
        st.caption(f"{len(filtered)} workouts in selected date range")
        for w in filtered:
            with st.expander(f"{'✅' if w['status']=='Completed' else '⏳'}  {w['workout_date']}  ·  {w['exercise_name']}  ·  {w['duration']} min"):
                with st.form(f"edit_workout_{w['workout_id']}"):
                    x,y=st.columns(2); ex=x.text_input("Exercise",w["exercise_name"]); d=y.date_input("Date",date.fromisoformat(w["workout_date"]))
                    dur=x.number_input("Duration",1,600,int(w["duration"])); cal=y.number_input("Calories",0,10000,int(w["calories_burned"]))
                    note=x.text_area("Notes",w["notes"] or ""); stat=y.selectbox("Status",["Completed","Pending"],index=["Completed","Pending"].index(w["status"]))
                    linked_template=next((r for r in routines if r["routine_name"].strip().casefold()==(w.get("routine_name") or "").strip().casefold()),None)
                    routine_ids=[None]+[r["routine_id"] for r in routines]; current=linked_template["routine_id"] if linked_template else None
                    rid=y.selectbox("Linked routine",routine_ids,format_func=lambda rid:"No routine" if rid is None else next((r["routine_name"] for r in routines if r["routine_id"]==rid),"Routine"),index=routine_ids.index(current))
                    a,b=st.columns(2); update=a.form_submit_button("Save changes"); delete=b.form_submit_button("Delete record")
                    if update:
                        error=validate_workout(ex,dur,cal)
                        if error: st.error(error)
                        else: DB.save_record(WorkoutRecord(user["user_id"],d.isoformat(),ex.strip(),dur,cal,note,stat,rid),w["workout_id"]); set_flash("success","Workout updated."); st.rerun()
                    if delete: st.session_state.confirm_delete_record=w["workout_id"]; st.rerun()
                if st.session_state.get("confirm_delete_record")==w["workout_id"]:
                    st.warning("Delete this workout record?")
                    a,b=st.columns(2)
                    if a.button("Confirm delete",key=f"confirm_w_{w['workout_id']}"): DB.delete_record(w["workout_id"]); st.session_state.pop("confirm_delete_record",None); set_flash("success","Workout deleted."); st.rerun()
                    if b.button("Cancel",key=f"cancel_w_{w['workout_id']}"): st.session_state.pop("confirm_delete_record",None); st.rerun()
        if not filtered: st.info("No records in this date range.")

elif page == "Meals & Calories":
    heading("Meals & Calories", "Log what you eat each day. Enter the portion weight and FitTrack estimates the calories.")
    if not user:
        st.info("Create a profile first to track meals.")
    else:
        st.caption("Calorie values are generic estimates per 100 g. Brand, recipe and cooking method can change actual nutrition. For packaged foods, choose Custom and enter the label's kcal per 100 g.")
        st.subheader("Add food consumed")
        a,b,c=st.columns(3)
        meal_date=a.date_input("Date consumed",value=date.today(),key="meal_add_date")
        meal_type=b.selectbox("Meal",["Breakfast","Lunch","Dinner","Snack"],key="meal_add_type")
        food_options=list(FOOD_CALORIES_PER_100G)+["Custom food (use nutrition label)"]
        selected_food=c.selectbox("Food item",food_options,key="meal_add_food")
        if selected_food=="Custom food (use nutrition label)":
            x,y=st.columns(2)
            food_name=x.text_input("Food name",key="meal_custom_name")
            calories_per_100g=y.number_input("Label calories per 100 g",min_value=0.0,max_value=1000.0,value=100.0,step=1.0,key="meal_custom_calories")
        else:
            food_name=selected_food
            calories_per_100g=FOOD_CALORIES_PER_100G[selected_food]
            st.caption(f"Catalog estimate: {calories_per_100g} kcal per 100 g")
        weight_grams=st.number_input("Amount consumed (grams)",min_value=1.0,max_value=5000.0,value=100.0,step=10.0,key="meal_weight")
        preview=calculate_calories(weight_grams,calories_per_100g)
        st.metric("Estimated calories for this portion",f"{preview:,} kcal")
        if st.button("Add food to this day",type="primary",key="save_meal"):
            error=validate_meal(food_name,weight_grams,calories_per_100g)
            if error: st.error(error)
            else:
                DB.save_meal(MealRecord(user["user_id"],meal_date.isoformat(),meal_type,food_name.strip(),weight_grams,calories_per_100g,preview))
                set_flash("success",f"Added {food_name.strip()} ({preview} kcal) to {meal_date.strftime('%B %-d')}.")
                st.rerun()

        st.divider()
        view_date=st.date_input("View meals for",value=date.today(),key="meal_view_date")
        daily_meals=DB.meals(user["user_id"],view_date.isoformat())
        st.subheader(view_date.strftime("%A, %B %-d"))
        total_intake=sum(m["total_calories"] for m in daily_meals)
        mc1,mc2=st.columns(2)
        mc1.metric("Estimated daily calories",f"{total_intake:,} kcal")
        mc2.metric("Food items logged",len(daily_meals))
        if daily_meals:
            for meal in daily_meals:
                with st.expander(f"{meal['meal_type']} · {meal['food_name']} · {meal['weight_grams']:g} g · {meal['total_calories']} kcal"):
                    st.caption(f"Calculation: {meal['weight_grams']:g} g × {meal['calories_per_100g']:g} kcal / 100 g")
                    if st.session_state.get("confirm_delete_meal")==meal["meal_id"]:
                        st.warning("Delete this meal entry?")
                        yes,no=st.columns(2)
                        if yes.button("Confirm delete",key=f"confirm_meal_{meal['meal_id']}"):
                            DB.delete_meal(meal["meal_id"]); st.session_state.pop("confirm_delete_meal",None); set_flash("success","Meal entry deleted."); st.rerun()
                        if no.button("Cancel",key=f"cancel_meal_{meal['meal_id']}"):
                            st.session_state.pop("confirm_delete_meal",None); st.rerun()
                    elif st.button("Delete entry",key=f"delete_meal_{meal['meal_id']}"):
                        st.session_state.confirm_delete_meal=meal["meal_id"]; st.rerun()
            st.dataframe(pd.DataFrame(daily_meals)[["meal_type","food_name","weight_grams","calories_per_100g","total_calories"]],use_container_width=True,hide_index=True)
        else:
            st.info("No food logged for this date yet. Add foods above to build your daily intake log.")

elif page == "Cheat Meals & Days":
    heading("Cheat Meals & Days", "Log a treat meal or a planned day off, and save a short reminder for yourself.")
    if not user:
        st.info("Create a profile first to log cheat meals or days.")
    else:
        event_date=st.date_input("Date",value=date.today(),key="cheat_event_date")
        event_type=st.radio("What are you logging?",["Cheat meal","Cheat day"],horizontal=True,key="cheat_event_type")
        signature=f"{user['user_id']}:{event_date.isoformat()}"
        if event_type=="Cheat day" and st.session_state.get("cheat_reviewed_signature")!=signature:
            saved_videos=[entry for entry in DB.cheat_entries(user["user_id"]) if entry["video_name"]]
            if saved_videos:
                reminder=saved_videos[0]
                st.session_state.cheat_gate_id=reminder["cheat_id"]
                st.session_state.cheat_gate_signature=signature
                st.session_state.cheat_gate_started=time.time()
                st.rerun()

        st.caption("For every cheat day, save a short video explaining your reason. FitTrack checks the actual MP4/MOV duration and rejects clips longer than 45 seconds.")
        reason=st.text_area("Why are you planning this? Add any details you want to remember.",key="cheat_reason")
        uploaded_video=None
        duration=None
        if event_type=="Cheat day":
            uploaded_video=st.file_uploader("Upload your reason video (MP4 or MOV, maximum 45 seconds)",type=["mp4","mov"],key="cheat_video_upload")
            if uploaded_video is not None:
                try:
                    duration=video_duration_seconds(uploaded_video.getvalue())
                    problem=validate_video_duration(duration)
                    if problem: st.error(problem)
                    else: st.success(f"Video length: {duration:.1f} seconds. This is within the 45-second limit.")
                except ValueError as error:
                    st.error(str(error))
        if st.button("Save cheat entry",type="primary",key="save_cheat_entry"):
            if not reason.strip():
                st.error("Add a short reason or note before saving.")
            elif event_type=="Cheat day" and (uploaded_video is None or duration is None or validate_video_duration(duration)):
                st.error("A valid MP4/MOV reason video of 45 seconds or less is required for a cheat day.")
            else:
                video_bytes=uploaded_video.getvalue() if uploaded_video is not None else None
                video_name=uploaded_video.name if uploaded_video is not None else ""
                video_mime=("video/quicktime" if video_name.lower().endswith(".mov") else "video/mp4") if video_name else ""
                entry_id=DB.save_cheat_entry(CheatDayRecord(user["user_id"],event_date.isoformat(),event_type,reason.strip(),video_name,video_mime,duration or 0,video_bytes))
                if event_type=="Cheat day":
                    st.session_state.cheat_gate_id=entry_id
                    st.session_state.cheat_gate_signature=signature
                    st.session_state.cheat_gate_started=time.time()
                set_flash("success",f"{event_type} saved.")
                st.rerun()

        st.divider()
        st.subheader("Saved entries")
        entries=DB.cheat_entries(user["user_id"])
        if entries:
            for entry in entries:
                with st.expander(f"{entry['event_date']} · {entry['event_type']} · {entry['reason'][:70]}"):
                    st.write(entry["reason"])
                    if entry["video_name"]:
                        st.caption(f"Saved video: {entry['video_name']} · {entry['video_duration']:g} seconds")
                        if st.button("Play saved reminder",key=f"play_cheat_{entry['cheat_id']}"):
                            st.session_state.cheat_gate_id=entry["cheat_id"]
                            st.session_state.cheat_gate_signature=f"{user['user_id']}:{entry['event_date']}"
                            st.session_state.cheat_gate_started=time.time()
                            st.rerun()
                    if st.session_state.get("confirm_delete_cheat")==entry["cheat_id"]:
                        st.warning("Delete this entry and its saved video?")
                        yes,no=st.columns(2)
                        if yes.button("Confirm delete",key=f"confirm_cheat_{entry['cheat_id']}"):
                            DB.delete_cheat_entry(entry["cheat_id"]); st.session_state.pop("confirm_delete_cheat",None); set_flash("success","Entry deleted."); st.rerun()
                        if no.button("Cancel",key=f"cancel_cheat_{entry['cheat_id']}"):
                            st.session_state.pop("confirm_delete_cheat",None); st.rerun()
                    elif st.button("Delete entry",key=f"delete_cheat_{entry['cheat_id']}"):
                        st.session_state.confirm_delete_cheat=entry["cheat_id"]; st.rerun()
        else:
            st.info("No cheat meals or days logged yet.")

elif page == "Journal":
    heading("Daily Journal", "Keep private notes about your training, meals and how the day felt.")
    if not user:
        st.info("Create a profile first to use your journal.")
    else:
        with st.form("journal_add"):
            a,b=st.columns(2)
            entry_date=a.date_input("Journal date",value=date.today())
            mood=b.selectbox("How did today feel?",["Great","Good","Okay","Tired","Stressed","Other"])
            title=st.text_input("Title")
            thoughts=st.text_area("Your thoughts",height=140,placeholder="Write a few notes about today...")
            if st.form_submit_button("Save journal entry",type="primary"):
                if not title.strip() or not thoughts.strip(): st.error("Add a title and some thoughts before saving.")
                else:
                    DB.save_journal_entry(JournalEntry(user["user_id"],entry_date.isoformat(),title.strip(),mood,thoughts.strip()))
                    set_flash("success","Journal entry saved."); st.rerun()
        st.subheader("Past entries")
        for entry in DB.journal_entries(user["user_id"]):
            with st.expander(f"{entry['entry_date']} · {entry['mood']} · {entry['title']}"):
                with st.form(f"edit_journal_{entry['journal_id']}"):
                    edit_date=st.date_input("Date",value=date.fromisoformat(entry["entry_date"]))
                    moods=["Great","Good","Okay","Tired","Stressed","Other"]
                    edit_mood=st.selectbox("Mood",moods,index=moods.index(entry["mood"]) if entry["mood"] in moods else 0)
                    edit_title=st.text_input("Title",value=entry["title"])
                    edit_thoughts=st.text_area("Thoughts",value=entry["thoughts"],height=130)
                    save_edit=st.form_submit_button("Update entry")
                    if save_edit:
                        if edit_title.strip() and edit_thoughts.strip():
                            DB.save_journal_entry(JournalEntry(user["user_id"],edit_date.isoformat(),edit_title.strip(),edit_mood,edit_thoughts.strip()),entry["journal_id"])
                            set_flash("success","Journal entry updated."); st.rerun()
                        else: st.error("Title and thoughts cannot be empty.")
                if st.session_state.get("confirm_delete_journal")==entry["journal_id"]:
                    st.warning("Delete this journal entry?")
                    yes,no=st.columns(2)
                    if yes.button("Confirm delete",key=f"confirm_journal_{entry['journal_id']}"):
                        DB.delete_journal_entry(entry["journal_id"]); st.session_state.pop("confirm_delete_journal",None); set_flash("success","Journal entry deleted."); st.rerun()
                    if no.button("Cancel",key=f"cancel_journal_{entry['journal_id']}"):
                        st.session_state.pop("confirm_delete_journal",None); st.rerun()
                elif st.button("Delete entry",key=f"delete_journal_{entry['journal_id']}"):
                    st.session_state.confirm_delete_journal=entry["journal_id"]; st.rerun()

elif page == "Reports":
    heading("Reports & Insights", "A clear picture of your training consistency and effort.")
    if not user: st.info("Create a profile to see reports.")
    else:
        ws=DB.records(user["user_id"]); done=[w for w in ws if w["status"]=="Completed"]; pending=len(ws)-len(done)
        metric_row([("Completed workouts",len(done),None),("Total duration",f"{sum(w['duration'] for w in done)} min",None),("Calories burned",sum(w["calories_burned"] for w in done),None),("Pending workouts",pending,None)])
        st.subheader("Daily intake and activity")
        report_date=st.date_input("Report date",value=date.today(),key="report_meal_date")
        day_meals=DB.meals(user["user_id"],report_date.isoformat())
        day_workouts=[w for w in ws if w["workout_date"]==report_date.isoformat() and w["status"]=="Completed"]
        report_a,report_b=st.columns(2)
        report_a.metric("Calories consumed",f"{sum(m['total_calories'] for m in day_meals):,} kcal",f"{len(day_meals)} foods")
        report_b.metric("Workout activity",f"{sum(w['duration'] for w in day_workouts)} min",f"{len(day_workouts)} sessions")
        if day_meals:
            st.dataframe(pd.DataFrame(day_meals)[["meal_type","food_name","weight_grams","total_calories"]],use_container_width=True,hide_index=True)
        left,right=st.columns(2)
        with left:
            st.subheader("Workout completion")
            counts=pd.DataFrame({"Status":["Completed","Pending"],"Workouts":[len(done),pending]})
            if ws: st.bar_chart(counts.set_index("Status"),color="#E6005C",height=280)
            else: st.info("Log workouts to populate your report.")
        with right:
            st.subheader("Weekly workout activity")
            start=date.today()-timedelta(days=6); days=[(start+timedelta(days=i)).isoformat() for i in range(7)]
            counts=[sum(w["workout_date"]==d and w["status"]=="Completed" for w in ws) for d in days]
            st.bar_chart(pd.DataFrame({"Day":[date.fromisoformat(d).strftime("%a") for d in days],"Completed workouts":counts}).set_index("Day"),color="#FF2D8D")
        st.subheader("Workout history")
        if ws: st.dataframe(pd.DataFrame(ws),use_container_width=True,hide_index=True)
        else: st.info("No workout records available yet.")

        st.divider()
        st.subheader("Download an admin-ready report")
        st.caption("Create a PDF with your routine, workout, food, cheat-day, and journal details for the selected date range.")
        pdf_a,pdf_b=st.columns(2)
        pdf_start=pdf_a.date_input("Report starts",value=date.today()-timedelta(days=30),key="pdf_start")
        pdf_end=pdf_b.date_input("Report ends",value=date.today(),key="pdf_end")
        if pdf_start>pdf_end:
            st.error("Start date must be on or before end date.")
        else:
            try:
                pdf_bytes=build_fitness_pdf(user,DB.routine_templates(user["user_id"]),DB.records(user["user_id"]),
                    DB.meals(user["user_id"]),DB.cheat_entries(user["user_id"]),DB.journal_entries(user["user_id"]),pdf_start,pdf_end)
            except Exception:
                logging.exception("FitFlow admin PDF generation failed")
                st.error("FitFlow couldn't prepare the PDF. Please review your saved entries and try again.")
            else:
                st.download_button(
                    "Download admin report (PDF)",
                    data=pdf_bytes,
                    file_name=f"fitflow-admin-report-{pdf_start.isoformat()}-to-{pdf_end.isoformat()}.pdf",
                    mime="application/pdf",
                    type="primary",
                    key="download_admin_report",
                )

