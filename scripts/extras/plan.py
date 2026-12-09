"""Watch-guide planner math (SPEC section 4: finish-date math is unit tested).

The browser runs the same rules in extras/ui/plan.js; tests/test_extras.py checks the two agree.

Rules
  - Night 1 is the start day (today in the browser). With `nights` watch nights a week, night k falls
    floor((k - 1) * 7 / nights) days after the start: 7 a week = every day, 1 a week = the same weekday each week,
    5 a week = five of every seven days.
  - Watch nights needed = ceil(episodes / pace). The finish date is the day of the last watch night.
  - Recommended starts each franchise at its start-here season; "From Season 1" takes every season.
  - Time per episode is the season's streaming estimate (no ads) or its TV slot (with ads).

Franchise records use the watch bundle's compact shape: {"k", "start", "s": [[season, episodes, premiere, finale,
streamMin, partial, slotMin], ...]}.
"""
import math

ORDER = ["rhori", "rhony", "rhobh", "rhoa", "rhonj", "rhoc", "rhop", "rhoslc", "rhom", "rhod", "rhodubai", "rhugt", "rhodc"]
DEFAULT = {"f": "all", "rec": True, "pace": 2, "nights": 5, "st": True}


def day_offset(night, nights_per_week):
    """Days after the start day that watch night `night` (1-based) falls on."""
    return 0 if night <= 1 else (night - 1) * 7 // nights_per_week


def seasons_for(fr, rec):
    start = fr["start"] if rec else 1
    return [s for s in fr["s"] if s[0] >= start]


def plan(franchises, opts):
    """Return the plan: totals plus one row per season with its first and last watch night and day offsets."""
    o = dict(DEFAULT, **opts)
    by = {f["k"]: f for f in franchises}
    keys = [k for k in ORDER if k in by] if o["f"] == "all" else [o["f"]]
    rows, run, minutes = [], 0, 0
    for k in keys:
        for s in seasons_for(by[k], o["rec"]):
            first = run // o["pace"] + 1
            run += s[1]
            minutes += s[1] * (s[4] if o["st"] else s[6])
            last = math.ceil(run / o["pace"])
            rows.append({"k": k, "season": s[0], "episodes": s[1], "partial": bool(s[5]),
                         "firstNight": first, "lastNight": last,
                         "firstDay": day_offset(first, o["nights"]), "lastDay": day_offset(last, o["nights"])})
    nights = math.ceil(run / o["pace"]) if run else 0
    return {"keys": keys, "episodes": run, "minutes": minutes, "hours": minutes / 60, "nights": nights,
            "finishDay": day_offset(nights, o["nights"]) if nights else 0, "rows": rows}


def span(days):
    """Plain-words length of a plan that lasts `days` calendar days (used where the page can't know today's date)."""
    if days <= 1:
        return "1 day"
    if days < 14:
        return f"{days} days"
    if days < 120:
        return f"{round(days / 7)} weeks"
    if days < 730:
        return f"{round(days / 30.44)} months"
    return f"{days / 365.25:.1f} years"
