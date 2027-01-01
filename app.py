"""Interactive portfolio: a data story for employers, with a fit check they can adjust."""

import html
import uuid

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import db
import inbox
from charts import BAR, CARD, CHARTS, GRID, INK, MARK, MUTED, PAGE, style

NAVY, GOLD = "#14213d", "#d9b66f"

TEXT = {
    "he": {
        "name": "עדן לוי",
        "title": "אנליסט עסקי ונתונים",
        "lead": "מבנקאות עסקית, דרך בקרה וייעוץ ללקוחות, ועד ניתוח עסקי ונתונים. קו אחד עובר בכל התפקידים: לקחת נתונים, לבדוק אותם, ולהפוך אותם לבסיס להחלטה.",
        "kpi_total": "שנות ניסיון", "kpi_analyst": "שנים כאנליסט ב-KONE", "kpi_adv": "יכולות ברמה מתקדמת",
        "of": "מתוך",
        "tabs": ["הסיפור", "הכישורים", "פרויקטים", "בדיקת התאמה", "איך זה בנוי", "השארת הודעה"],
        "story_h": "ארבע תחנות, קו אחד",
        "today": "היום", "years": "שנים",
        "study": "השכלה ורישיונות", "in_progress": "בתהליך, סיום צפוי ב-{date}", "ongoing": "בתהליך, עוד לא נספר בדירוג", "languages": "**שפות:** עברית (שפת אם), אנגלית (בינונית־גבוהה), ערבית (בסיסית)",
        "skills_h": "חוזקות, ועל מה הן נשענות",
        "skills_p": "כל תחום מפורק למיקרו-יכולות, וכל אחת מדורגת בנפרד. הדירוג הוא הערכה עצמית לפי כללים קבועים, ולא מבחן חיצוני.",
        "scale": "סולם הדירוג",
        "category": "תחום", "all": "הכול",
        "cats": {"data": "נתונים", "automation": "אוטומציה", "ai": "כלי AI", "business": "עסקי", "domain": "ידע מקצועי וניהול"},
        "levels": {1: "היכרות", 3: "בסיסי", 5: "עצמאי", 7: "מתקדם", 9: "מתקדם מאוד"},
        "pick_skill": "בחרו יכולת כדי לראות את הראיות",
        "level": "רמה", "evidence": "ראיות", "table": "הצגה כטבלה", "skill": "יכולת",
        "kinds": {"work": "עבודה", "project": "פרויקט", "education": "לימודים"},
        "no_evidence": "היכולת מופיעה בקורות החיים, אבל עוד אין לה כאן דוגמה תומכת.",
        "projects_h": "פרויקטים ודוחות",
        "projects_p": "פתחו פרויקט כדי לראות את השלבים, הבדיקות והיכולות שמאחוריו. הדוחות בנויים סביב גרפים, כדי שמי שמחליט יקלוט את התמונה מהר. הגרפים מציגים נתונים מדומים, כי נתוני החברה חסויים. הפרויקטים האישיים ותרגילי הקורס נבנו בעזרת כלי AI.",
        "kinds_p": {"work": "מהעבודה ב-KONE", "personal": "פרויקטים אישיים", "course": "תרגילי קורס"}, "open_p": "לפרטי הפרויקט", "back": "חזרה לכל הפרויקטים",
        "visual": "איך זה נראה", "step": "איך זה עובד", "check": "מה נבדק", "open": "מה עוד פתוח", "tools": "כלים", "used": "היכולות בפרויקט",
        "problem": "הבעיה", "approach": "הגישה", "result": "התוצאה",
        "fit_h": "בדקו התאמה למשרה שלכם",
        "fit_p": "בחרו משרה קרובה לשלכם ושנו את הדרישות. הציון מתעדכן מיד, והפערים מוצגים בגלוי.",
        "role": "סוג המשרה", "edit": "התאמת הדרישות למשרה שלכם", "req_skills": "כישורים נדרשים",
        "req_level": "רמה נדרשת", "weight": "חשיבות", "weights": {1: "יתרון", 2: "חשוב", 3: "חובה"},
        "fit_score": "ציון התאמה", "strong": "עומד בדרישה", "gaps": "פערים שכדאי להכיר",
        "none_gaps": "אין פערים מול הדרישות שבחרתם.", "none_strong": "אין כישור שעומד במלוא הדרישה.",
        "have": "הרמה הקיימת", "need": "הרמה הנדרשת", "pick_one": "בחרו לפחות כישור אחד.",
        "gap_line": "{name}: {have}, נדרש {need}",
        "fit_note": "דרישות ברירת המחדל הן הערכה של משרה טיפוסית. הציון עוזר לכוון שיחה, ולא מחליף ראיון.",
        "how_h": "איך הדשבורד מחשב",
        "how_p": "הנתונים נמצאים בקובצי CSV, נטענים ל-SQLite ומחושבים ב-SQL. ‏Python מציג את התוצאה. הדשבורד נבנה בעזרת כלי AI, ולכן אינו נספר כראיה לכישורי SQL או Python.",
        "rules": "| הערכה עצמית | נקודת פתיחה | מה מוסיף נקודה | עד |\n|---|---|---|---|\n| מתקדם | 7 | עבודה שבה היכולת הייתה במרכז. נקודה נוספת על עבודה שנייה כזו או על תוצאה מוכחת | 9 |\n| עצמאי | 5 | עבודה שבה היכולת הייתה במרכז. נקודה נוספת על 3 עבודות כאלה, על תוצאה מוכחת וניסיון משני תפקידים, או על רישיון מקצועי | 7 |\n| בסיסי | 3 | עבודה שבה היכולת הייתה במרכז, או קורס שהסתיים | 4 |\n| נלמד בפרויקטים | 1 | פרויקט ראשון, ונקודה נוספת על פרויקט שני. סיום קורס מתאים מוסיף 2 נקודות | 5 |\n| היכרות | 1 | – | 1 |",
        "rules_note": "רמת התחום היא הממוצע המעוגל של המיקרו-יכולות שלו. הציון 10 לא ניתן לאף יכולת, כי הוא דורש אימות חיצוני.",
        "show_sql": "בחרו שאילתה", "queries": {"skill_ratings": "דירוג היכולות", "fit": "ציון ההתאמה", "skill_evidence": "ראיות ליכולת", "project_skills": "היכולות בפרויקט", "headline": "המספרים בראש הדף"},
        "view_sql": "חוקי הדירוג (views.sql)", "contact": "יצירת קשר", "nav": "ניווט",
        "msg_link": "השארת פרטים", "msg_h": "השארת הודעה", "msg_p": "יש משרה או פרויקט מתאימים? השאירו פרטים ותקבלו תשובה. מספיק מייל או טלפון.",
        "fields": {"name": "שם", "email": "מייל", "phone": "טלפון", "link": "קישור לתיאור המשרה (לא חובה)", "message": "הודעה"},
        "fix": {"name": "חסר שם.", "message": "חסרה הודעה.", "reply": "צריך למלא מייל או טלפון, כדי שאפשר יהיה לחזור אליכם.", "email": "כתובת המייל לא תקינה.", "phone": "מספר הטלפון לא תקין.", "link": "הקישור לא תקין."},
        "send": "שליחה", "sent": "ההודעה נשלחה. תודה!", "not_sent": "השליחה לא הצליחה, והפרטים שמילאתם נשמרו בטופס. נסו שוב, או פנו במייל או בלינקדאין שבראש הדף.",
        "too_many": "נשלחו כבר כמה הודעות מהביקור הזה. אפשר לפנות גם במייל או בלינקדאין שבראש הדף.",
        "privacy": "הפרטים נשמרים באופן פרטי ומשמשים רק לחזרה אליכם. האתר סופר צפיות בלי לשמור פרטים מזהים.",
    },
    "en": {
        "name": "Eden Levi",
        "title": "Business & Data Analyst",
        "lead": "From business banking, through control and client advice, to business and data analysis. One thread runs through every role: take data, check it, and turn it into the basis for a decision.",
        "kpi_total": "Years of experience", "kpi_analyst": "Years as an analyst at KONE", "kpi_adv": "Abilities at advanced level",
        "of": "of",
        "tabs": ["The story", "Skills", "Projects", "Fit check", "How it works", "Leave a message"],
        "story_h": "Four stops, one thread",
        "today": "today", "years": "years",
        "study": "Education and licenses", "in_progress": "in progress, expected to finish on {date}", "ongoing": "In progress, not counted in the rating yet", "languages": "**Languages:** Hebrew (native), English (high intermediate), Arabic (basic)",
        "skills_h": "Strengths, and what backs them up",
        "skills_p": "Each area is split into micro-skills, and each one is rated separately. The rating is a self-assessment based on fixed rules, not an external test.",
        "scale": "Rating scale",
        "category": "Area", "all": "All",
        "cats": {"data": "Data", "automation": "Automation", "ai": "AI tools", "business": "Business", "domain": "Domain & leadership"},
        "levels": {1: "Exposure", 3: "Basic", 5: "Skilled", 7: "Advanced", 9: "Very advanced"},
        "pick_skill": "Pick a skill to see its evidence",
        "level": "Level", "evidence": "Evidence", "table": "Show as table", "skill": "Skill",
        "kinds": {"work": "Work", "project": "Project", "education": "Education"},
        "no_evidence": "This skill is on the CV, but there is no supporting example here yet.",
        "projects_h": "Projects and reports",
        "projects_p": "Open a project to see its steps, checks and the skills behind it. The reports are built around charts, so decision makers get the picture quickly. The charts use simulated data, because company data is confidential. The personal projects and course exercises were built with AI tools.",
        "kinds_p": {"work": "From work at KONE", "personal": "Personal projects", "course": "Course exercises"}, "open_p": "Project details", "back": "Back to all projects",
        "visual": "What it looks like", "step": "How it works", "check": "What was tested", "open": "What is still open", "tools": "Tools", "used": "Skills in this project",
        "problem": "Problem", "approach": "Approach", "result": "Result",
        "fit_h": "Check the fit for your role",
        "fit_p": "Pick a role close to yours and change the requirements. The score updates right away, and gaps are shown openly.",
        "role": "Type of role", "edit": "Adjust the requirements to your role", "req_skills": "Required skills",
        "req_level": "Required level", "weight": "Importance", "weights": {1: "Nice to have", 2: "Important", 3: "Must have"},
        "fit_score": "Fit score", "strong": "Meets the requirement", "gaps": "Gaps to know about",
        "none_gaps": "No gaps against the requirements you chose.", "none_strong": "No skill fully meets its requirement.",
        "have": "Current level", "need": "Required level", "pick_one": "Pick at least one skill.",
        "gap_line": "{name}: {have}, {need} required",
        "fit_note": "The default requirements are an estimate of a typical role. The score helps start a conversation and does not replace an interview.",
        "how_h": "How the dashboard calculates",
        "how_p": "The data lives in CSV files, is loaded into SQLite and calculated in SQL. Python displays the result. The dashboard was built with AI tools, so it does not count as evidence for SQL or Python skills.",
        "rules": "| Self-assessment | Starts at | What adds a point | Up to |\n|---|---|---|---|\n| Advanced | 7 | Work where the skill was central. One more for a second such piece of work or a proven outcome | 9 |\n| Skilled | 5 | Work where the skill was central. One more for 3 such pieces of work, for a proven outcome plus experience from two roles, or for a professional license | 7 |\n| Basic | 3 | Work where the skill was central, or a finished course | 4 |\n| Learned in projects | 1 | A first project, and one more for a second. Finishing a relevant course adds 2 points | 5 |\n| Exposure | 1 | – | 1 |",
        "rules_note": "An area's level is the rounded average of its micro-skills. No skill gets a 10, because that would need external validation.",
        "show_sql": "Pick a query", "queries": {"skill_ratings": "Skill ratings", "fit": "Fit score", "skill_evidence": "Evidence for a skill", "project_skills": "Skills in a project", "headline": "Numbers at the top"},
        "view_sql": "Rating rules (views.sql)", "contact": "Contact", "nav": "Navigation",
        "msg_link": "Leave your details", "msg_h": "Leave a message", "msg_p": "Have a matching role or project? Leave your details to get a reply. An email or a phone number is enough.",
        "fields": {"name": "Name", "email": "Email", "phone": "Phone", "link": "Link to the job description (optional)", "message": "Message"},
        "fix": {"name": "Name is missing.", "message": "Message is missing.", "reply": "Fill in an email or a phone number, so a reply is possible.", "email": "The email address is not valid.", "phone": "The phone number is not valid.", "link": "The link is not valid."},
        "send": "Send", "sent": "The message was sent. Thank you!", "not_sent": "The message could not be sent. Your details are still in the form. Try again, or use the email or LinkedIn at the top of the page.",
        "too_many": "Several messages were already sent in this visit. You can also use the email or LinkedIn at the top of the page.",
        "privacy": "Your details are kept private and used only to reply to you. The site counts views without storing identifying details.",
    },
}


@st.cache_resource
def connection():
    return db.build_database()


def table(sql: str, params=None) -> pd.DataFrame:
    return db.read(connection(), sql, params)


def inject_css(lang: str) -> None:
    direction, side = ("rtl", "right") if lang == "he" else ("ltr", "left")
    st.markdown(
        f"""<style>
        .block-container {{ max-width: 1080px; padding-top: 3rem; }}
        .stMainBlockContainer, [data-baseweb="popover"] {{ direction: {direction}; }}
        .stMarkdown, [data-testid="stWidgetLabel"], [role="listbox"] {{ text-align: {side}; }}
        .stMainBlockContainer :is(h1, h2, h3, h4, li, th, td) {{ text-align: {side} !important; }}
        .stMarkdown ul {{ padding-inline-start: 1.3rem; }}
        .stMarkdown li {{ margin-inline: 0; }}
        .stPlotlyChart, .stCode, .stDataFrame, .stMainBlockContainer input {{ direction: ltr; }}
        .stMainBlockContainer input {{ unicode-bidi: plaintext; text-align: {side}; }}
        .stMainBlockContainer h2 {{ padding-top: 1.5rem; }}
        .st-key-hero_box {{ background: {NAVY}; color: #f6f1e6; border-radius: 6px; border-bottom: 3px solid {GOLD}; padding: 2.5rem 2.5rem 2rem; margin-bottom: 1.8rem; }}
        .hero .name {{ font-family: 'Frank Ruhl Libre', serif; font-size: 3.2rem; font-weight: 500; line-height: 1.1; }}
        .hero .role {{ color: {GOLD}; font-size: 1.15rem; margin: .4rem 0 1.2rem; }}
        .hero .lead {{ font-size: 1.15rem; line-height: 1.7; max-width: 46rem; }}
        .contact a, .st-key-hero_message button, .st-key-hero_message button p {{ color: {GOLD} !important; text-decoration: underline; }}
        .st-key-hero_message button {{ padding: 0; min-height: 0; }}
        .st-key-hero_contact {{ gap: .2rem .6rem !important; }}
        .st-key-hero_contact [data-testid="stMarkdownContainer"], .st-key-hero_contact p {{ margin: 0 !important; }}
        .st-key-hero_box .hero {{ margin-bottom: 1rem; }}
        .contact, .st-key-hero_message button p {{ font-size: 1rem; line-height: 1.6; }}
        .hero .facts {{ display: flex; flex-wrap: wrap; gap: 1rem 3.5rem; margin-top: 1.8rem; }}
        .hero .facts b {{ display: block; font-family: 'Frank Ruhl Libre', serif; font-size: 2.2rem; font-weight: 500; line-height: 1.15; }}
        .hero .facts span {{ color: #cfd3de; font-size: .95rem; }}
        [data-testid="stButtonGroup"] button {{ border-radius: 4px !important; border: 1px solid {GRID} !important; margin: 0 !important; margin-inline-end: 6px !important; background: {CARD}; }}
        [data-testid="stButtonGroup"] button[aria-checked="true"] {{ background: {NAVY} !important; border-color: {NAVY} !important; }}
        [data-testid="stButtonGroup"] button[aria-checked="true"] * {{ color: {GOLD} !important; }}
        .area {{ font-family: 'Frank Ruhl Libre', serif; font-size: 1.5rem; font-weight: 700; margin: 1.2rem 0 .7rem; }}
        .cards {{ columns: 2; column-gap: 1rem; margin-bottom: 1rem; }}
        .skill {{ break-inside: avoid; background: {CARD}; border: 1px solid {GRID}; border-radius: 6px; padding: 1rem 1.2rem; margin-bottom: 1rem; }}
        .row {{ display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: .3rem 0; }}
        .row.main {{ font-weight: 700; font-size: 1.08rem; }}
        .row.main + .row {{ border-top: 1px solid {GRID}; margin-top: .4rem; padding-top: .6rem; }}
        .meter {{ display: flex; align-items: center; gap: 2px; flex: none; }}
        .meter i {{ width: 5px; height: 8px; border-radius: 2px; background: {GRID}; }}
        .meter i.on {{ background: {BAR}; }}
        .meter em {{ font-style: normal; font-weight: 400; font-size: .9rem; color: {MUTED}; width: 5.5rem; white-space: nowrap; }}
        .meter b {{ width: 1.3rem; margin-inline-start: .4rem; text-align: center; }}
        .steps {{ list-style: none; padding: 0 !important; margin: 0; counter-reset: s; }}
        .steps li {{ counter-increment: s; position: relative; padding: 0 0 1.1rem; padding-inline-start: 3rem; margin: 0; line-height: 1.6; }}
        .steps li::before {{ content: counter(s); position: absolute; inset-inline-start: 0; top: 0; width: 1.8rem; height: 1.8rem; line-height: 1.8rem; text-align: center; border-radius: 50%; background: {NAVY}; color: {GOLD}; font-weight: 600; z-index: 1; }}
        .steps li:not(:last-child)::after {{ content: ""; position: absolute; inset-inline-start: .87rem; top: 1.8rem; bottom: 0; width: 1px; background: {MARK}; }}
        .fit {{ font-family: 'Frank Ruhl Libre', serif; font-size: 4.2rem; font-weight: 500; line-height: 1.1; color: {NAVY}; }}
        @media (max-width: 700px) {{
            .cards {{ columns: 1; }}
            .st-key-hero_box {{ padding: 1.6rem 1.3rem; }}
            .hero .name {{ font-size: 2.5rem; }}
            .hero .facts {{ gap: 1rem 2rem; }}
        }}
        </style>""",
        unsafe_allow_html=True,
    )


def label_rows(fig: go.Figure, names: pd.Series, rtl: bool) -> None:
    """Write each name above its bar, so bars keep the full width on a phone."""
    for row, name in enumerate(names):
        # The right-to-left mark keeps names that mix Hebrew and English in order.
        text = f"\u202b{name}\u202c" if rtl else name
        side = "right" if rtl else "left"
        fig.add_annotation(xref="paper", x=1 if rtl else 0, xanchor=side, y=row, yshift=19, text=text, showarrow=False, borderpad=0, bgcolor=PAGE)


def level_axis(fig: go.Figure, t: dict, rtl: bool) -> None:
    # In Hebrew the bars grow from right to left.
    fig.update_xaxes(range=[10.4, 0] if rtl else [0, 10.4], tickangle=0, tickfont_size=13, tickvals=list(t["levels"]), ticktext=[f"{n}<br>{name}" for n, name in t["levels"].items()])


def show(fig: go.Figure, key: str) -> None:
    st.plotly_chart(fig, key=key, theme=None, config={"displayModeBar": False})


def timeline(roles: pd.DataFrame, t: dict, lang: str) -> go.Figure:
    now = pd.Timestamp.now().year
    end = roles.end_year.fillna(now)
    span = [f"{int(s)}–{t['today'] if pd.isna(e) else int(e)}" for s, e in zip(roles.start_year, roles.end_year)]
    if lang == "he":
        # Only the current role mixes digits and Hebrew, so only it needs the right-to-left mark.
        span = [f"\u202b{years}\u202c" if t["today"] in years else years for years in span]
    labels = roles[f"org_{lang}"] + " | " + roles[f"title_{lang}"]
    fig = go.Figure(go.Bar(
        y=list(range(len(roles))), x=end - roles.start_year, base=roles.start_year, orientation="h", width=0.36,
        marker=dict(color=BAR, cornerradius=4), text=span, textposition="inside", insidetextanchor="middle",
        textangle=0, textfont=dict(color="#ffffff", size=12), customdata=list(zip(labels, span)),
        hovertemplate="%{customdata[0]}<br>%{customdata[1]}<extra></extra>",
    ))
    rtl = lang == "he"
    style(fig, 90 + 56 * len(roles), rtl)
    label_rows(fig, roles[f"org_{lang}"], rtl)
    ticks = sorted({*roles.start_year.astype(int), now})
    fig.update_xaxes(tickvals=ticks, range=[now + 0.8, ticks[0] - 0.8] if rtl else [ticks[0] - 0.8, now + 0.8], tickangle=0)
    fig.update_yaxes(range=[len(roles) - 0.6, -0.8])
    return fig


def level_name(level: int, t: dict) -> str:
    """Each name covers two points: 7 and 8 are both 'advanced'."""
    return t["levels"][level - (level + 1) % 2]


def level_text(level: int, t: dict) -> str:
    return f"{level_name(level, t)} ({level})"


def meter(level: int, t: dict) -> str:
    pips = "".join("<i class='on'></i>" if n <= level else "<i></i>" for n in range(1, 11))
    return f"<span class='meter'>{pips}<b>{level}</b><em>{level_name(level, t)}</em></span>"


def skill_cards(skills: pd.DataFrame, t: dict, lang: str) -> str:
    cards = []
    for _, group in skills.groupby("group_id", sort=False):
        rows = "".join(
            f"<div class='row{' main' if pd.isna(s['parent_id']) else ''}'><span>{html.escape(s[f'name_{lang}'])}</span>{meter(s['level'], t)}</div>"
            for s in group.to_dict("records")
        )
        cards.append(f"<div class='skill'>{rows}</div>")
    return f"<div class='cards'>{''.join(cards)}</div>"


def full_names(skills: pd.DataFrame, lang: str) -> dict:
    """Skill id to name, with the area in front of a micro-skill."""
    names = dict(zip(skills.skill_id, skills[f"name_{lang}"]))
    return {i: names[i] if pd.isna(p) else f"{names[p]}: {names[i]}" for i, p in zip(skills.skill_id, skills.parent_id)}


def fit_chart(result: pd.DataFrame, t: dict, lang: str) -> go.Figure:
    rows, names = list(range(len(result))), result[f"name_{lang}"]
    fig = go.Figure()
    fig.add_bar(
        y=rows, x=result.level, orientation="h", width=0.22, name=t["have"], marker=dict(color=BAR, cornerradius=4),
        customdata=[[name, level_text(level, t)] for name, level in zip(names, result.level)],
        hovertemplate="%{customdata[0]}<br>" + t["have"] + ": %{customdata[1]}<extra></extra>",
    )
    fig.add_scatter(
        y=rows, x=result.required_level, mode="markers", name=t["need"],
        marker=dict(symbol="line-ns", size=18, line=dict(width=4, color=MARK)),
        customdata=[[name, level_text(level, t)] for name, level in zip(names, result.required_level)],
        hovertemplate="%{customdata[0]}<br>" + t["need"] + ": %{customdata[1]}<extra></extra>",
    )
    rtl = lang == "he"
    style(fig, 110 + 48 * len(result), rtl)
    label_rows(fig, names, rtl)
    level_axis(fig, t, rtl)
    fig.update_yaxes(range=[len(result) - 0.6, -0.8])
    return fig


def story_section(t: dict, lang: str) -> None:
    st.header(t["story_h"])
    roles = table("SELECT * FROM roles ORDER BY start_year DESC")
    show(timeline(roles, t, lang), "timeline")
    achievements = table("SELECT * FROM achievements")
    for role in roles.to_dict("records"):
        current = pd.isna(role["end_year"])
        end = t["today"] if current else int(role["end_year"])
        st.subheader(role[f"org_{lang}"])
        st.caption(f"{role[f'title_{lang}']}, {role['start_year']}–{end}")
        st.markdown(f"**{role[f'lesson_{lang}']}**")
        items = achievements[achievements.role_id == role["role_id"]][f"text_{lang}"]
        st.markdown("\n".join(f"- {text}" for text in items))
    st.subheader(t["study"])
    for item in table("SELECT * FROM education").to_dict("records"):
        parts = [item[f"name_{lang}"]]
        if item["status"] == "in_progress":
            parts.append(t["in_progress"].format(date=pd.Timestamp(item["expected_end"]).strftime("%d.%m.%Y")))
        elif pd.notna(item["years"]):
            parts.append(item["years"])
        st.markdown("- " + " | ".join(parts))
    st.markdown(t["languages"])


def skills_section(t: dict, lang: str, skills: pd.DataFrame) -> None:
    st.header(t["skills_h"])
    st.write(t["skills_p"])
    st.caption(f"{t['scale']}: " + ", ".join(f"{n}–{n + 1} {name}" for n, name in t["levels"].items()))
    options = ["all", *t["cats"]]
    category = st.radio(t["category"], options, horizontal=True, format_func=lambda c: t["all"] if c == "all" else t["cats"][c])
    shown = skills if category == "all" else skills[skills.category == category]
    for key, title in t["cats"].items():
        rows = shown[shown.category == key]
        if not rows.empty:
            st.markdown(f"<div class='area'>{title}</div>{skill_cards(rows, t, lang)}", unsafe_allow_html=True)

    names = full_names(shown, lang)
    rated = shown[shown.is_group == 0]
    chosen = st.selectbox(t["pick_skill"], list(rated.skill_id), format_func=names.get, key=f"skill_{category}")
    evidence = db.run_query(connection(), "skill_evidence", skill_id=chosen)
    if evidence.empty:
        st.info(t["no_evidence"])
    for e in evidence.to_dict("records"):
        text = t["ongoing"] if e["status"] == "in_progress" else e[f"text_{lang}"]
        st.markdown(f"- **{t['kinds'][e['kind']]} | {e[f'source_{lang}']}**" + (f"  \n  {text}" if pd.notna(text) else ""))

    with st.expander(t["table"]):
        st.table(pd.DataFrame({
            t["skill"]: rated.skill_id.map(names), t["level"]: rated.level.map(lambda n: level_text(n, t)), t["evidence"]: rated.evidence_items,
        }).set_index(t["skill"]))


def open_project(project_id: str | None) -> None:
    if project_id:
        st.query_params["project"] = project_id
    else:
        st.query_params.pop("project", None)


def example_charts(project_id: str, lang: str, limit: int | None = None) -> None:
    charts = CHARTS.get(project_id, [])[:limit]
    # On the project page two charts sit side by side, and a card shows only the first.
    for column, (build, he, en) in zip(st.columns(max(len(charts), 1)), charts):
        with column:
            st.markdown(f"**{he if lang == 'he' else en}**")
            show(build(lang), f"{project_id}_{build.__name__}")


def projects_section(t: dict, lang: str) -> None:
    projects = table("SELECT * FROM projects").set_index("project_id", drop=False)
    chosen = st.query_params.get("project")
    if chosen in projects.index:
        project_page(projects.loc[chosen], t, lang)
        return
    st.header(t["projects_h"])
    st.write(t["projects_p"])
    for kind, title in t["kinds_p"].items():
        cards = projects[projects.kind == kind].to_dict("records")
        st.subheader(title)
        for start in range(0, len(cards), 2):
            for column, p in zip(st.columns(2), cards[start:start + 2]):
                with column.container(border=True, height="stretch"):
                    st.markdown(f"**{p[f'name_{lang}']}**")
                    st.write(p[f"problem_{lang}"])
                    if p["project_id"] in CHARTS:
                        example_charts(p["project_id"], lang, limit=1)
                    st.caption(p["tools"])
                    st.button(t["open_p"], key=f"open_{p['project_id']}", on_click=open_project, args=[p["project_id"]])


def project_page(p: pd.Series, t: dict, lang: str) -> None:
    st.button(t["back"], on_click=open_project, args=[None])
    st.header(p[f"name_{lang}"])
    # The year of a work project is not known, only the start of the role.
    st.caption(p[f"status_{lang}"] if p.kind == "work" else f"{p[f'status_{lang}']}, {int(p.year)}")
    for part in ("problem", "approach", "result"):
        st.markdown(f"**{t[part]}:** {p[f'{part}_{lang}']}")

    if p.project_id in CHARTS:
        st.subheader(t["visual"])
        example_charts(p.project_id, lang)

    details = table("SELECT * FROM project_details WHERE project_id = ? ORDER BY position", [p.project_id])
    main, side = st.columns([3, 2], gap="large")
    texts = {kind: rows[f"text_{lang}"] for kind, rows in details.groupby("kind")}
    with main:
        if "step" in texts:
            st.subheader(t["step"])
            st.markdown("<ol class='steps'>" + "".join(f"<li>{html.escape(x)}</li>" for x in texts["step"]) + "</ol>", unsafe_allow_html=True)
        for kind in ("check", "open"):
            if kind in texts:
                st.subheader(t[kind])
                st.markdown("\n".join(f"- {x}" for x in texts[kind]))
    with side:
        st.subheader(t["used"])
        used = db.run_query(connection(), "project_skills", project_id=p.project_id)
        rows = "".join(
            f"<div class='row'><span>{html.escape(s[f'name_{lang}'])}</span>{meter(s['level'], t)}</div>"
            for s in used.to_dict("records")
        )
        st.markdown(f"<div class='skill'>{rows}</div>", unsafe_allow_html=True)
        st.subheader(t["tools"])
        st.markdown("\n".join(f"- {x}" for x in p.tools.split(", ")))


def fit_section(t: dict, lang: str, skills: pd.DataFrame) -> None:
    st.header(t["fit_h"])
    st.write(t["fit_p"])
    targets = table("SELECT * FROM target_roles")
    target_names = dict(zip(targets.target_id, targets[f"name_{lang}"]))
    ids = list(target_names)
    linked = st.query_params.get("role")
    st.session_state.setdefault("target", linked if linked in ids else ids[0])
    target = st.selectbox(t["role"], ids, format_func=target_names.get, key="target")

    defaults = table(
        "SELECT * FROM target_requirements WHERE target_id = ? ORDER BY weight DESC, skill_id", [target]
    ).set_index("skill_id")
    names = full_names(skills, lang)

    with st.expander(t["edit"]):
        st.session_state.setdefault(f"req_{target}", list(defaults.index))
        chosen = st.multiselect(t["req_skills"], list(names), format_func=names.get, key=f"req_{target}")
        requirements = []
        for skill in chosen:
            known = skill in defaults.index
            st.session_state.setdefault(f"level_{target}_{skill}", int(defaults.required_level[skill]) if known else 5)
            st.session_state.setdefault(f"weight_{target}_{skill}", int(defaults.weight[skill]) if known else 2)
            left, right = st.columns(2)
            level = left.selectbox(
                f"{names[skill]}: {t['req_level']}", list(t["levels"]), format_func=lambda n: level_text(n, t),
                key=f"level_{target}_{skill}",
            )
            weight = right.selectbox(
                f"{names[skill]}: {t['weight']}", list(t["weights"]), format_func=t["weights"].get,
                key=f"weight_{target}_{skill}",
            )
            requirements.append({"skill_id": skill, "required_level": level, "weight": weight})

    if not requirements:
        st.info(t["pick_one"])
        return

    result = db.fit(connection(), requirements)
    st.markdown(f"{t['fit_score']}<div class='fit'>{result.fit_score.iloc[0]:.0f}%</div>", unsafe_allow_html=True)
    show(fit_chart(result, t, lang), "fit")

    met, gaps = st.columns(2)
    with met:
        st.subheader(t["strong"])
        rows = result[result.gap >= 0][f"name_{lang}"]
        st.markdown("\n".join(f"- {n}" for n in rows) or t["none_strong"])
    with gaps:
        st.subheader(t["gaps"])
        rows = result[result.gap < 0]
        st.markdown("\n".join(
            "- " + t["gap_line"].format(name=n, have=level_text(h, t), need=level_text(r, t))
            for n, h, r in zip(rows[f"name_{lang}"], rows.level, rows.required_level)
        ) or t["none_gaps"])
    st.caption(t["fit_note"])


def how_section(t: dict) -> None:
    st.header(t["how_h"])
    st.write(t["how_p"])
    st.markdown(t["rules"])
    st.caption(t["rules_note"])
    name = st.selectbox(t["show_sql"], list(t["queries"]), format_func=t["queries"].get)
    st.code(db.query_text(name), language="sql")
    with st.expander(t["view_sql"]):
        st.code((db.ROOT / "sql/views.sql").read_text(encoding="utf-8"), language="sql")


def message_section(t: dict, lang: str, source: str | None) -> None:
    st.header(t["msg_h"])
    st.write(t["msg_p"])
    # A new form number after each message gives an empty form. After a failure the text stays.
    sent = st.session_state.setdefault("sent", 0)
    if st.session_state.pop("just_sent", False):
        st.success(t["sent"])
    if sent >= inbox.MAX_MESSAGES:
        st.info(t["too_many"])
        return
    with st.form(f"message_{sent}"):
        limits = {"name": 100, "email": 200, "phone": 30, "link": 500}
        # Containers are created in reading order, so the name comes before the email and phone.
        top, (left, right), below = st.container(), st.columns(2), st.container()
        places = {"name": top, "email": left, "phone": right, "link": below}
        form = {f: places[f].text_input(t["fields"][f], max_chars=n, key=f"msg_{f}_{sent}") for f, n in limits.items()}
        form["message"] = st.text_area(t["fields"]["message"], max_chars=3000, height=160, key=f"msg_message_{sent}")
        pressed = st.form_submit_button(t["send"], type="primary")
    st.caption(t["privacy"])
    if not pressed:
        return
    wrong = inbox.problems(form)
    if wrong:
        st.error("  \n".join(t["fix"][f] for f in wrong))
        return
    data = {k: v.strip() for k, v in form.items()} | {"link": inbox.clean_link(form["link"]), "source": source or "direct", "kind": "message"}
    if inbox.post(inbox.address(), data):
        st.session_state.update(sent=sent + 1, just_sent=True)
        st.rerun()
    st.error(t["not_sent"])


def contact(t: dict) -> str:
    """Contact details come from Streamlit secrets, so they stay out of the public repo."""
    try:
        details = {k: html.escape(v) for k, v in dict(st.secrets.get("contact", {})).items()}
    except FileNotFoundError:
        details = {}
    links = []
    if details.get("email"):
        links.append(f"<a href='mailto:{details['email']}'>{details['email']}</a>")
    if details.get("linkedin"):
        links.append(f"<a href='{details['linkedin']}' target='_blank'>LinkedIn</a>")
    return f"<div class='contact'>{t['contact']}: {' | '.join(links)}</div>" if links else ""


def open_message() -> None:
    st.session_state["section"] = "message"


def hero(t: dict) -> None:
    head = db.run_query(connection(), "headline").iloc[0]
    facts = [
        (int(head.total_years), t["kpi_total"]),
        (int(head.analyst_years), t["kpi_analyst"]),
        (f"{int(head.advanced_skills)} {t['of']} {int(head.all_skills)}", t["kpi_adv"]),
    ]
    box = st.container(key="hero_box")
    box.markdown(
        f"<div class='hero'><div class='name'>{t['name']}</div><div class='role'>{t['title']}</div>"
        f"<div class='lead'>{t['lead']}</div><div class='facts'>"
        + "".join(f"<div><b>{value}</b><span>{label}</span></div>" for value, label in facts)
        + "</div></div>",
        unsafe_allow_html=True,
    )
    links, form = contact(t), inbox.address()
    if links or form:
        row = box.container(key="hero_contact", horizontal=True, vertical_alignment="center", gap="small")
        if links:
            row.markdown(links, unsafe_allow_html=True, width="content")
        if form:
            row.button(t["msg_link"], key="hero_message", on_click=open_message, type="tertiary")


def main() -> None:
    st.set_page_config(page_title="Eden Levi | Data & Skills Portfolio", page_icon="📊", layout="wide")
    # Streamlit drops the state of widgets that are not on screen. Keep the employer's
    # requirements when they move to another section and back.
    for key in list(st.session_state):
        if str(key).startswith(("target", "req_", "level_", "weight_")):
            st.session_state[key] = st.session_state[key]
    start = "en" if st.query_params.get("lang") == "en" else "he"
    labels = {"he": "עברית", "en": "English"}
    lang = st.radio("Language", list(labels), index=list(labels).index(start), format_func=labels.get,
                    horizontal=True, label_visibility="collapsed")
    t = TEXT[lang]
    inject_css(lang)

    hero(t)
    skills = db.run_query(connection(), "skill_ratings")
    # Not st.tabs: on narrow right-to-left screens its scroll button covers the first tab.
    sections = {
        "story": lambda: story_section(t, lang),
        "skills": lambda: skills_section(t, lang, skills),
        "projects": lambda: projects_section(t, lang),
        "fit": lambda: fit_section(t, lang, skills),
        "how": lambda: how_section(t),
    }
    source = st.query_params.get("src")
    if inbox.address():
        sections["message"] = lambda: message_section(t, lang, source)
    names = dict(zip(sections, t["tabs"]))
    section = st.segmented_control(
        t["nav"], list(sections), format_func=names.get, required=True, key="section",
        default=st.query_params["section"] if st.query_params.get("section") in sections else "projects" if "project" in st.query_params else "fit" if "role" in st.query_params else "story", label_visibility="collapsed",
    )
    project = st.query_params.get("project") if section == "projects" else None
    known = project and not table("SELECT 1 FROM projects WHERE project_id = ?", [project]).empty
    inbox.track(st.session_state.setdefault("visit", uuid.uuid4().hex), source, lang, f"project: {project}" if known else section)
    sections[section]()


main()
