"""Create downloadable FitTrack PDF summaries using ReportLab."""
from datetime import date
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


NAVY = colors.HexColor("#111827")
BLUE = colors.HexColor("#3B82F6")
PALE = colors.HexColor("#EFF6FF")


def _text(value):
    """Escape user-entered text before using it in a ReportLab Paragraph."""
    value = str(value if value is not None else "")
    value = value.encode("latin-1", "replace").decode("latin-1")
    return escape(value).replace("\n", "<br/>")


def _cell(value, style):
    return Paragraph(_text(value), style)


def _section(title, rows, headers, widths, styles, empty_text):
    heading, body = styles["h2"], styles["body"]
    result = [Paragraph(_text(title), heading), Spacer(1, 5)]
    if not rows:
        result.append(Paragraph(_text(empty_text), body))
        return result
    data = [[_cell(value, styles["table_header"]) for value in headers]]
    data += [[_cell(value, styles["table_cell"]) for value in row] for row in rows]
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#CBD5E1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    result.extend([table, Spacer(1, 12)])
    return result


def build_fitness_pdf(user, routines, workouts, meals, cheat_entries, journal, start_date, end_date):
    """Return a PDF containing the selected profile's full activity details."""
    start_text, end_text = start_date.isoformat(), end_date.isoformat()
    workouts = [r for r in workouts if start_text <= r["workout_date"] <= end_text]
    meals = [r for r in meals if start_text <= r["meal_date"] <= end_text]
    cheat_entries = [r for r in cheat_entries if start_text <= r["event_date"] <= end_text]
    journal = [r for r in journal if start_text <= r["entry_date"] <= end_text]

    buffer = BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="TitleFit", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=21,
                              leading=26, textColor=NAVY, alignment=TA_CENTER, spaceAfter=6))
    styles.add(ParagraphStyle(name="SubFit", parent=styles["Normal"], fontSize=9, leading=13,
                              textColor=colors.HexColor("#64748B"), alignment=TA_CENTER, spaceAfter=16))
    styles.add(ParagraphStyle(name="H2Fit", parent=styles["Heading2"], fontSize=13, leading=16,
                              textColor=NAVY, spaceBefore=9, spaceAfter=2))
    styles.add(ParagraphStyle(name="BodyFit", parent=styles["BodyText"], fontSize=9, leading=13,
                              textColor=colors.HexColor("#334155")))
    styles.add(ParagraphStyle(name="TableFit", parent=styles["BodyText"], fontSize=7.5, leading=9.5,
                              textColor=colors.HexColor("#1F2937")))
    styles.add(ParagraphStyle(name="TableHeaderFit", parent=styles["BodyText"], fontName="Helvetica-Bold",
                              fontSize=7.5, leading=9, textColor=colors.white))
    styles_map={"h2":styles["H2Fit"],"body":styles["BodyFit"],"table_cell":styles["TableFit"],"table_header":styles["TableHeaderFit"]}

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#E2E8F0"))
        canvas.line(0.6*inch, 0.52*inch, 7.9*inch, 0.52*inch)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))
        canvas.drawString(0.6*inch, 0.34*inch, "FitTrack - Personal activity report")
        canvas.drawRightString(7.9*inch, 0.34*inch, f"Page {doc.page}")
        canvas.restoreState()

    doc=SimpleDocTemplate(buffer,pagesize=letter,rightMargin=.6*inch,leftMargin=.6*inch,
                          topMargin=.58*inch,bottomMargin=.7*inch,title="FitTrack Fitness Report",
                          author="FitTrack")
    story=[Paragraph("FitTrack Activity Report",styles["TitleFit"]),
           Paragraph(f"{_text(user['full_name'])} &nbsp; | &nbsp; {start_text} to {end_text}",styles["SubFit"])]
    story += _section("Fitness routines",[
        (r["routine_name"],r["exercise_name"],r["workout_type"],f"{r['duration']} min",r["difficulty"],r["scheduled_day"],r["status"],r.get("description","")) for r in routines
    ],["Routine","Exercise","Type","Time","Level","Day","Status","Details"],
      [1.05*inch,1.05*inch,.72*inch,.48*inch,.63*inch,.62*inch,.75*inch,1.3*inch],styles_map,"No routines saved.")
    story += _section("Workout records",[
        (w["workout_date"],w["exercise_name"],w.get("routine_name") or "-",f"{w['duration']} min",f"{w['calories_burned']} kcal",w["status"],w.get("notes","")) for w in workouts
    ],["Date","Exercise","Routine","Duration","Burned","Status","Notes"],
      [.78*inch,1.15*inch,1.05*inch,.7*inch,.62*inch,.77*inch,1.43*inch],styles_map,"No workouts in this period.")
    story += _section("Food consumed",[
        (m["meal_date"],m["meal_type"],m["food_name"],f"{m['weight_grams']:g} g",f"{m['calories_per_100g']:g} kcal/100g",f"{m['total_calories']} kcal") for m in meals
    ],["Date","Meal","Food","Portion","Reference","Estimated total"],
      [.82*inch,.76*inch,1.5*inch,.7*inch,1.12*inch,1.7*inch],styles_map,"No foods logged in this period.")
    story += _section("Cheat meals and days",[
        (c["event_date"],c["event_type"],c["reason"],c["video_name"] or "No video",f"{c['video_duration']:g} sec" if c["video_name"] else "-") for c in cheat_entries
    ],["Date","Type","Reason / notes","Saved video","Length"],
      [.82*inch,.85*inch,2.5*inch,1.7*inch,.73*inch],styles_map,"No cheat meals or days logged.")
    story += _section("Journal",[
        (j["entry_date"],j["mood"],j["title"],j["thoughts"]) for j in journal
    ],["Date","Mood","Title","Thoughts"],
      [.85*inch,1*inch,1.45*inch,3.3*inch],styles_map,"No journal entries in this period.")
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return buffer.getvalue()
