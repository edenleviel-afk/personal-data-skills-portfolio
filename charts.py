"""Example charts for the report projects.

Every number here is made up. The charts show how a report reads, not company data,
and each figure says so on its face.
"""

import numpy as np
import plotly.graph_objects as go

# BAR and MARK were checked together for contrast and color blindness on PAGE.
BAR, MARK, INK, MUTED, GRID = "#2d5f9e", "#b07d2b", "#1a2233", "#5d6472", "#e6dfd1"
PAGE, CARD = "#faf7f1", "#fffdf9"

MONTHS = {
    "he": ["ינו", "פבר", "מרץ", "אפר", "מאי", "יוני", "יולי", "אוג", "ספט", "אוק", "נוב", "דצמ"],
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
}


def style(fig: go.Figure, height: int, rtl: bool) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=8, r=8, t=36, b=40), plot_bgcolor=PAGE, paper_bgcolor=PAGE,
        font=dict(family="Assistant, 'Segoe UI', sans-serif", size=14, color=INK), dragmode=False,
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=1 if rtl else 0, xanchor="right" if rtl else "left"),
        hoverlabel=dict(bgcolor=CARD, font_color=INK),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, tickfont_color=MUTED, fixedrange=True)
    fig.update_yaxes(showgrid=False, zeroline=False, showticklabels=False, fixedrange=True)
    return fig


def _letters(lang: str, count: int) -> list[str]:
    return list("אבגדהוזחטי" if lang == "he" else "ABCDEFGHIJ")[:count]


def _finish(fig: go.Figure, lang: str, x_title: str = "") -> go.Figure:
    he = lang == "he"
    style(fig, 300, he)
    fig.update_layout(showlegend=False, margin=dict(l=8, r=8, t=34, b=48), plot_bgcolor=CARD, paper_bgcolor=CARD)
    # The right-to-left mark keeps the percent sign at the end of a Hebrew title.
    text = f"\u202b{x_title}\u202c" if he else x_title
    fig.update_xaxes(title=dict(text=text, font=dict(size=13, color=MUTED)), tickangle=0, showgrid=False)
    fig.add_annotation(
        xref="paper", yref="paper", x=1 if he else 0, xanchor="right" if he else "left", y=1, yanchor="bottom", yshift=10,
        text="נתונים מדומים להמחשה" if he else "Simulated data, for illustration", showarrow=False, font=dict(size=12, color=MUTED),
    )
    return fig


def overtime_trend(lang: str) -> go.Figure:
    hours = [11.8, 12.1, 11.6, 12.4, 12.0, 12.6, 18.9, 12.9, 13.1, 13.4, 13.2, 13.8]
    peak = hours.index(max(hours))
    unit = "שעות נוספות לעובד" if lang == "he" else "Overtime hours per employee"
    fig = go.Figure(go.Scatter(
        x=MONTHS[lang], y=hours, mode="lines+markers", line=dict(color=BAR, width=2),
        marker=dict(opacity=1, size=[13 if i == peak else 8 for i in range(12)], color=[MARK if i == peak else BAR for i in range(12)]),
        hovertemplate="%{x}<br>" + unit + ": %{y}<extra></extra>",
    ))
    for i, shift in ((0, 16), (peak, 18), (11, 16)):
        fig.add_annotation(x=i, y=hours[i], text=f"{hours[i]}", showarrow=False, yshift=shift)
    fig.update_yaxes(range=[8, 21.5])
    return _finish(fig, lang, unit)


def overtime_managers(lang: str) -> go.Figure:
    hours = [9.8, 12.2, 11.4, 19.6, 12.9, 10.7]
    mean = sum(hours) / len(hours)
    names = [("מנהל " if lang == "he" else "Mgr. ") + x for x in _letters(lang, 6)]
    fig = go.Figure(go.Bar(
        x=names, y=hours, width=0.5, marker=dict(color=[MARK if h == max(hours) else BAR for h in hours], cornerradius=4),
        text=hours, textposition="inside", insidetextanchor="middle", textangle=0, textfont_color="#ffffff", hovertemplate="%{x}: %{y}<extra></extra>",
    ))
    fig.add_hline(y=mean, line=dict(color=MUTED, width=1.5, dash="dot"))
    fig.update_yaxes(range=[0, 21])
    title = f"ממוצע שעות נוספות לעובד. הקו: הממוצע הכללי, {mean:.1f}" if lang == "he" else f"Average overtime per employee. Line: overall average, {mean:.1f}"
    return _finish(fig, lang, title)


def survey_scatter(lang: str) -> go.Figure:
    calls = [-14, -9, -6, -2, 1, 4, 8, 12, 17, 21]
    score = [8.7, 8.1, 8.6, 7.8, 8.2, 6.9, 7.3, 6.6, 8.8, 8.9]
    top = [c > 15 and s > 8.5 for c, s in zip(calls, score)]
    area, x_title, y_title = ("אזור", "שינוי בכמות התקלות", "ציון שביעות רצון") if lang == "he" else ("Area", "Change in number of faults", "Satisfaction score")
    names = [f"{area} {x}" for x in _letters(lang, 10)]
    slope, start = np.polyfit(calls, score, 1)
    ends = [-17, 24]
    fig = go.Figure(go.Scatter(x=ends, y=[start + slope * x for x in ends], mode="lines", line=dict(color=MUTED, width=1.5, dash="dot"), hoverinfo="skip"))
    fig.add_scatter(
        x=calls, y=score, mode="markers", customdata=names,
        marker=dict(size=13, color=[MARK if t else BAR for t in top], line=dict(color=CARD, width=2)),
        hovertemplate="%{customdata}<br>" + x_title + ": %{x}%<br>" + y_title + ": %{y}<extra></extra>",
    )
    for x, y, name, t in zip(calls, score, names, top):
        if t:
            fig.add_annotation(x=x, y=y, text=name, showarrow=False, yshift=18)
    _finish(fig, lang, x_title)
    fig.update_yaxes(range=[6.2, 9.6], showticklabels=True, tickvals=[7, 8, 9], tickfont_color=MUTED, showgrid=True, gridcolor=GRID, title=dict(text=y_title, font=dict(size=13, color=MUTED)))
    fig.update_xaxes(range=[-18, 25], tickvals=[-10, 0, 10, 20], ticktext=["-10%", "0%", "+10%", "+20%"])
    fig.update_layout(margin_l=52)
    return fig


def kpi_target(lang: str) -> go.Figure:
    actual, target = [81, 83, 82, 85, 84, 87, 86, 89, 91, 90, 92, 94], 88
    names = ("בפועל", "יעד") if lang == "he" else ("Actual", "Target")
    fig = go.Figure(go.Scatter(
        x=MONTHS[lang], y=actual, mode="lines+markers", line=dict(color=BAR, width=2), marker=dict(size=8),
        hovertemplate="%{x}<br>" + names[0] + ": %{y}%<br>" + names[1] + f": {target}%<extra></extra>",
    ))
    fig.add_hline(y=target, line=dict(color=MARK, width=2, dash="dash"))
    fig.add_annotation(x=0, y=target, text=f"{names[1]} {target}%", showarrow=False, yshift=12)
    fig.add_annotation(x=11, y=actual[-1], text=f"{actual[-1]}%", showarrow=False, yshift=16)
    fig.update_yaxes(range=[77, 98])
    return _finish(fig, lang, "עמידה ביעד השירות לפי חודש (%)" if lang == "he" else "Service target met, by month (%)")


def dashboard_usage(lang: str) -> go.Figure:
    before, after = [38, 72, 45, 66, 30], [79, 83, 81, 80, 76]
    names = [("צוות " if lang == "he" else "Team ") + x for x in _letters(lang, 5)]
    old, new = ("לפני", "אחרי") if lang == "he" else ("Before", "After")
    fig = go.Figure()
    for name, b, a in zip(names, before, after):
        fig.add_scatter(x=[name, name], y=[b, a], mode="lines", line=dict(color=GRID, width=5), hoverinfo="skip", showlegend=False)
    for label, values, color in ((old, before, MARK), (new, after, BAR)):
        fig.add_scatter(x=names, y=values, name=label, mode="markers", marker=dict(size=13, color=color, line=dict(color=CARD, width=2)), hovertemplate="%{x}<br>" + label + ": %{y}%<extra></extra>")
    _finish(fig, lang, "משתמשים פעילים בדשבורד (%)" if lang == "he" else "Active dashboard users (%)")
    he = lang == "he"
    # The legend sits opposite the note, so the two never meet.
    fig.update_layout(showlegend=True, legend=dict(x=0 if he else 1, xanchor="left" if he else "right"))
    fig.update_layout(margin_l=36)
    fig.update_yaxes(range=[20, 95], showticklabels=True, tickvals=[25, 50, 75], tickfont_color=MUTED, showgrid=True, gridcolor=GRID)
    return fig


def pay_scenarios(lang: str) -> go.Figure:
    cost, budget = [96, 104, 99, 118], 100
    names = ["קיים", "חלופה א", "חלופה ב", "חלופה ג"] if lang == "he" else ["Current", "Option A", "Option B", "Option C"]
    fig = go.Figure(go.Bar(
        x=names, y=cost, width=0.5, marker=dict(color=[MARK if c > budget else BAR for c in cost], cornerradius=4),
        text=cost, textposition="inside", insidetextanchor="middle", textangle=0, textfont_color="#ffffff", hovertemplate="%{x}: %{y}<extra></extra>",
    ))
    fig.add_hline(y=budget, line=dict(color=INK, width=1.5, dash="dash"))
    fig.update_yaxes(range=[0, 124])
    return _finish(fig, lang, "עלות כל חלופה. הקו: התקציב (100)" if lang == "he" else "Cost of each option. Line: budget (100)")


# Project -> charts. The title says what the reader should take from the chart.
CHARTS = {
    "w_comp": [(pay_scenarios, "מבין שלוש החלופות, רק חלופה ב נשארת בתקציב", "Of the three options, only B stays within the budget")],
    "w_overtime": [
        (overtime_managers, "הצוות של מנהל ד מעלה את הממוצע הכללי", "Manager D's team pulls the overall average up"),
        (overtime_trend, "חודש חריג אחד, ולצידו עלייה איטית לאורך השנה", "One unusual month, next to a slow rise over the year"),
    ],
    "w_survey": [(survey_scatter, "שני אזורים עם יותר תקלות, ודווקא הציון הגבוה ביותר", "Two areas with more faults, yet the highest scores")],
    "w_bi": [
        (kpi_target, "היעד הושג באוגוסט ונשמר מאז", "The target was reached in August and has held since"),
        (dashboard_usage, "פערי השימוש בין הצוותים הצטמצמו", "The usage gaps between teams narrowed"),
    ],
}
