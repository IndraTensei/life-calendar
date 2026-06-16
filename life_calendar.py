#!/usr/bin/env python3
"""
life-calendar — Visualize your life as a grid of weeks.

Inspired by the "Your Life in Weeks" concept.
Each cell is one week. See how many weeks you've lived,
how many remain, and mark milestones along the way.
"""

import argparse
import calendar
import json
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

# ── Constants ────────────────────────────────────────────────────────────────

DEFAULT_LIFE_EXPECTANCY = 80
GRID_COLS = 52  # weeks per row (1 year)
CELL_WIDTH = 3   # characters per cell

# ANSI color codes
class Color:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BG_RED    = "\033[41m"
    BG_GREEN  = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE   = "\044m"
    BG_DARK   = "\033[48;5;236m"
    BG_LIVED  = "\033[48;5;28m"
    BG_NOW    = "\033[48;5;220m"
    BG_FUTURE = "\033[48;5;240m"
    BG_MILESTONE = "\033[48;5;129m"

# Milestone markers
MILESTONE_CHARS = {
    "education": "📚",
    "career":    "💼",
    "travel":    "✈️",
    "family":    "👨‍👩‍👧",
    "health":    "💪",
    "creative":  "🎨",
    "financial": "💰",
    "personal":  "⭐",
    "default":   "◆",
}

# ── Data helpers ──────────────────────────────────────────────────────────────

def weeks_between(start: date, end: date) -> int:
    """Return the number of complete weeks between two dates."""
    delta = (end - start).days
    return max(0, delta // 7)

def total_weeks_lived(birthdate: date, today: date = None) -> int:
    if today is None:
        today = date.today()
    return weeks_between(birthdate, today)

def total_weeks_remaining(birthdate: date, life_expectancy: int = DEFAULT_LIFE_EXPECTANCY, today: date = None) -> int:
    if today is None:
        today = date.today()
    death_date = birthdate.replace(year=birthdate.year + life_expectancy)
    return max(0, weeks_between(today, death_date))

def age_in_years(birthdate: date, today: date = None) -> float:
    if today is None:
        today = date.today()
    return (today - birthdate).days / 365.25

def week_to_date(birthdate: date, week_num: int) -> date:
    """Return the start date of the Nth week of life."""
    return birthdate + timedelta(weeks=week_num)

def date_to_week(birthdate: date, target: date) -> int:
    """Return which week of life a given date falls in."""
    return weeks_between(birthdate, target)

# ── Milestone loading ─────────────────────────────────────────────────────────

def get_milestones_path() -> Path:
    """Return the path to the milestones JSON file."""
    # Check env var first
    env_path = os.environ.get("LIFE_CALENDAR_MILESTONES")
    if env_path:
        return Path(env_path)
    # Default to ~/.life-calendar/milestones.json
    return Path.home() / ".life-calendar" / "milestones.json"

def load_milestones(path: Path = None) -> list:
    """Load milestones from a JSON file."""
    if path is None:
        path = get_milestones_path()
    if not path.exists():
        return []
    try:
        with open(path) as f:
            data = json.load(f)
        return data.get("milestones", [])
    except (json.JSONDecodeError, IOError):
        return []

def save_milestones(milestones: list, path: Path = None) -> None:
    """Save milestones to a JSON file."""
    if path is None:
        path = get_milestones_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump({"milestones": milestones}, f, indent=2)

def add_milestone(milestones: list, name: str, date_str: str, category: str = "default", emoji: str = None) -> list:
    """Add a milestone to the list."""
    entry = {
        "name": name,
        "date": date_str,
        "category": category,
        "emoji": emoji or MILESTONE_CHARS.get(category, MILESTONE_CHARS["default"]),
    }
    milestones.append(entry)
    # Sort by date
    milestones.sort(key=lambda m: m["date"])
    return milestones

# ── Rendering ─────────────────────────────────────────────────────────────────

def render_cell(state: str, milestone: dict = None, use_color: bool = True, compact: bool = False) -> str:
    """
    Render a single week cell.
    state: 'lived', 'current', 'future', 'milestone'
    """
    if not use_color:
        if state == "current":
            return "[+]"
        elif state == "lived":
            return " ■ "
        elif state == "milestone":
            return " ◆ "
        else:
            return " · "

    cw = CELL_WIDTH
    if state == "current":
        return f"{Color.BOLD}{Color.BG_NOW}{Color.BLACK} + {Color.RESET}"
    elif state == "lived":
        return f"{Color.BG_LIVED}   {Color.RESET}"
    elif state == "milestone":
        return f"{Color.BOLD}{Color.BG_MILESTONE}{Color.WHITE} ◆ {Color.RESET}"
    else:
        return f"{Color.BG_FUTURE}   {Color.RESET}"

def render_grid(birthdate: date, life_expectancy: int = DEFAULT_LIFE_EXPECTANCY,
                milestones: list = None, today: date = None,
                use_color: bool = True, compact: bool = False,
                show_labels: bool = True, year_markers: bool = True) -> str:
    """Render the full life calendar grid."""
    if today is None:
        today = date.today()
    if milestones is None:
        milestones = []

    total_years = life_expectancy
    total_weeks = total_years * GRID_COLS
    lived_weeks = total_weeks_lived(birthdate, today)
    current_week = lived_weeks

    # Build milestone week set
    milestone_weeks = {}
    for m in milestones:
        try:
            m_date = datetime.strptime(m["date"], "%Y-%m-%d").date()
            w = date_to_week(birthdate, m_date)
            milestone_weeks[w] = m
        except (ValueError, KeyError):
            continue

    lines = []
    age = age_in_years(birthdate, today)

    # Header
    if use_color:
        lines.append(f"\n  {Color.BOLD}{Color.CYAN}╔══════════════════════════════════════════════════════════════╗{Color.RESET}")
        lines.append(f"  {Color.BOLD}{Color.CYAN}║{Color.RESET}  {Color.BOLD}📅 Life Calendar{Color.RESET} — {Color.YELLOW}{birthdate.strftime('%B %d, %Y')}{Color.RESET}"
                     f"{' ' * max(0, 35 - len(birthdate.strftime('%B %d, %Y')))}{Color.CYAN}║{Color.RESET}")
        lines.append(f"  {Color.BOLD}{Color.CYAN}╚══════════════════════════════════════════════════════════════╝{Color.RESET}")
    else:
        lines.append(f"\n  📅 Life Calendar — {birthdate.strftime('%B %d, %Y')}")
        lines.append("  " + "=" * 62)

    lines.append("")

    # Stats bar
    pct = (lived_weeks / total_weeks) * 100 if total_weeks > 0 else 0
    remaining = total_weeks_remaining(birthdate, life_expectancy, today)
    bar_filled = int(pct / 2)
    bar_empty = 50 - bar_filled
    bar = "█" * bar_filled + "░" * bar_empty

    if use_color:
        lines.append(f"  {Color.BOLD}Age:{Color.RESET} {Color.YELLOW}{age:.1f}{Color.RESET} years  "
                     f"{Color.BOLD}Weeks lived:{Color.RESET} {Color.GREEN}{lived_weeks:,}{Color.RESET}  "
                     f"{Color.BOLD}Remaining:{Color.RESET} {Color.CYAN}{remaining:,}{Color.RESET}")
        lines.append(f"  {Color.BOLD}Progress:{Color.RESET} [{Color.GREEN}{bar[:bar_filled]}{Color.DIM}{bar[bar_filled:]}{Color.RESET}] {Color.YELLOW}{pct:.1f}%{Color.RESET}")
    else:
        lines.append(f"  Age: {age:.1f} years  Weeks lived: {lived_weeks:,}  Remaining: {remaining:,}")
        lines.append(f"  Progress: [{bar}] {pct:.1f}%")

    lines.append("")

    # Grid
    for year in range(total_years):
        year_start_week = year * GRID_COLS
        year_end_week = min((year + 1) * GRID_COLS, total_weeks)

        # Year label
        year_date = birthdate + timedelta(weeks=year_start_week)
        year_label = f"Age {year}"
        # Build row
        row_parts = []
        for week in range(year_start_week, year_end_week):
            if week == current_week:
                row_parts.append(render_cell("current", use_color=use_color, compact=compact))
            elif week in milestone_weeks:
                row_parts.append(render_cell("milestone", milestone_weeks[week], use_color=use_color, compact=compact))
            elif week < current_week:
                row_parts.append(render_cell("lived", use_color=use_color, compact=compact))
            else:
                row_parts.append(render_cell("future", use_color=use_color, compact=compact))

        # Print the row
        if show_labels:
            if use_color:
                line = f"  {Color.BOLD}{Color.BLUE}{year_label:>6}{Color.RESET} │{''.join(row_parts)}"
            else:
                line = f"  {year_label:>6} │{''.join(row_parts)}"
        else:
            line = f"  {''.join(row_parts)}"
        lines.append(line)

    # Legend
    lines.append("")
    if use_color:
        lines.append(f"  {Color.BG_LIVED}   {Color.RESET} Lived  "
                     f"{Color.BG_NOW}{Color.BLACK} + {Color.RESET} Current week  "
                     f"{Color.BG_MILESTONE}{Color.WHITE} ◆ {Color.RESET} Milestone  "
                     f"{Color.BG_FUTURE}   {Color.RESET} Future")
    else:
        lines.append("  ■ Lived  + Current week  ◆ Milestone  · Future")

    # Milestones list
    if milestones:
        lines.append("")
        if use_color:
            lines.append(f"  {Color.BOLD}{Color.MAGENTA}Milestones:{Color.RESET}")
        else:
            lines.append("  Milestones:")
        for m in milestones:
            try:
                m_date = datetime.strptime(m["date"], "%Y-%m-%d").date()
                w = date_to_week(birthdate, m_date)
                m_age = age_in_years(birthdate, m_date)
                emoji = m.get("emoji", "◆")
                if w <= current_week:
                    status = f"{Color.GREEN}✓{Color.RESET}" if use_color else "✓"
                else:
                    status = f"{Color.YELLOW}○{Color.RESET}" if use_color else "○"
                if use_color:
                    lines.append(f"    {status} {emoji} {Color.BOLD}{m['name']}{Color.RESET} — "
                                 f"{m_date.strftime('%b %d, %Y')} (age {m_age:.1f}, week {w:,})")
                else:
                    lines.append(f"    {status} {emoji} {m['name']} — "
                                 f"{m_date.strftime('%b %d, %Y')} (age {m_age:.1f}, week {w:,})")
            except (ValueError, KeyError):
                continue

    return "\n".join(lines)

def render_stats(birthdate: date, life_expectancy: int = DEFAULT_LIFE_EXPECTANCY,
                 today: date = None, use_color: bool = True) -> str:
    """Render detailed life statistics."""
    if today is None:
        today = date.today()

    age = age_in_years(birthdate, today)
    lived_weeks = total_weeks_lived(birthdate, today)
    remaining_weeks = total_weeks_remaining(birthdate, life_expectancy, today)
    total_weeks = life_expectancy * 52

    # Fun stats
    days_lived = (today - birthdate).days
    hours_lived = days_lived * 24
    heartbeats = hours_lived * 60 * 72  # ~72 bpm average
    breaths = hours_lived * 60 * 16     # ~16 breaths per minute
    sleeps = days_lived * 8 / 24        # ~8 hours sleep per day
    meals = days_lived * 3              # ~3 meals per day

    # Seasons
    seasons_lived = days_lived / 91.25  # ~91.25 days per season

    # Weekday distribution
    weekday_counts = [0] * 7
    d = birthdate
    while d <= today:
        weekday_counts[d.weekday()] += 1
        d += timedelta(days=1)
    most_common_day = calendar.day_name[max(range(7), key=lambda i: weekday_counts[i])]

    lines = []
    if use_color:
        lines.append(f"\n  {Color.BOLD}{Color.CYAN}📊 Life Statistics{Color.RESET}")
        lines.append(f"  {'─' * 45}")
        lines.append(f"  {Color.BOLD}Days lived:{Color.RESET}        {Color.YELLOW}{days_lived:,}{Color.RESET}")
        lines.append(f"  {Color.BOLD}Weeks lived:{Color.RESET}       {Color.YELLOW}{lived_weeks:,}{Color.RESET} / {total_weeks:,}")
        lines.append(f"  {Color.BOLD}Weeks remaining:{Color.RESET}   {Color.CYAN}{remaining_weeks:,}{Color.RESET}")
        lines.append(f"  {Color.BOLD}Hours lived:{Color.RESET}       {Color.YELLOW}{hours_lived:,}{Color.RESET}")
        lines.append(f"  {Color.BOLD}Seasons experienced:{Color.RESET} {Color.GREEN}{seasons_lived:.0f}{Color.RESET}")
        lines.append(f"")
        lines.append(f"  {Color.BOLD}{Color.MAGENTA}Estimated:{Color.RESET}")
        lines.append(f"  {Color.BOLD}Heartbeats:{Color.RESET}        {Color.RED}{heartbeats:,.0f}{Color.RESET}")
        lines.append(f"  {Color.BOLD}Breaths taken:{Color.RESET}     {Color.BLUE}{breaths:,.0f}{Color.RESET}")
        lines.append(f"  {Color.BOLD}Days spent sleeping:{Color.RESET} {Color.DIM}{sleeps:,.0f}{Color.RESET} ({sleeps/365.25:.1f} years)")
        lines.append(f"  {Color.BOLD}Meals eaten:{Color.RESET}        {Color.GREEN}{meals:,}{Color.RESET}")
        lines.append(f"")
        lines.append(f"  {Color.BOLD}Most common weekday:{Color.RESET} {Color.YELLOW}{most_common_day}{Color.RESET}")
    else:
        lines.append(f"\n  📊 Life Statistics")
        lines.append(f"  {'─' * 45}")
        lines.append(f"  Days lived:        {days_lived:,}")
        lines.append(f"  Weeks lived:       {lived_weeks:,} / {total_weeks:,}")
        lines.append(f"  Weeks remaining:   {remaining_weeks:,}")
        lines.append(f"  Hours lived:       {hours_lived:,}")
        lines.append(f"  Seasons experienced: {seasons_lived:.0f}")
        lines.append(f"")
        lines.append(f"  Estimated:")
        lines.append(f"  Heartbeats:        {heartbeats:,.0f}")
        lines.append(f"  Breaths taken:     {breaths:,.0f}")
        lines.append(f"  Days spent sleeping: {sleeps:,.0f} ({sleeps/365.25:.1f} years)")
        lines.append(f"  Meals eaten:        {meals:,}")
        lines.append(f"")
        lines.append(f"  Most common weekday: {most_common_day}")

    return "\n".join(lines)

def render_year_detail(birthdate: date, year: int, today: date = None,
                       use_color: bool = True) -> str:
    """Render a detailed view of a specific year."""
    if today is None:
        today = date.today()

    year_start = birthdate + timedelta(weeks=year * 52)
    year_end = birthdate + timedelta(weeks=(year + 1) * 52 - 1)

    lines = []
    if use_color:
        lines.append(f"\n  {Color.BOLD}{Color.CYAN}📆 Year {year} Detail{Color.RESET} "
                     f"({year_start.strftime('%b %d')} — {year_end.strftime('%b %d, %Y')})")
        lines.append(f"  {'─' * 50}")
    else:
        lines.append(f"\n  📆 Year {year} Detail ({year_start.strftime('%b %d')} — {year_end.strftime('%b %d, %Y')})")
        lines.append(f"  {'─' * 50}")

    # Month-by-month breakdown
    current = year_start
    month_num = 1
    while current < year_end and current < today + timedelta(weeks=52):
        month_name = current.strftime("%B")
        month_weeks = []
        for _ in range(4):
            if current >= year_end:
                break
            w = date_to_week(birthdate, current)
            if w < total_weeks_lived(birthdate, today):
                month_weeks.append("■")
            elif w == total_weeks_lived(birthdate, today):
                month_weeks.append("+")
            else:
                month_weeks.append("·")
            current += timedelta(weeks=1)

        bar = " ".join(month_weeks)
        if use_color:
            lines.append(f"  {Color.BOLD}{month_name:>10}{Color.RESET} │ {bar}")
        else:
            lines.append(f"  {month_name:>10} │ {bar}")

        month_num += 1
        if month_num > 12:
            break

    return "\n".join(lines)

# ── CLI ───────────────────────────────────────────────────────────────────────

def create_sample_milestones(birthdate: date) -> list:
    """Create sample milestones based on birthdate."""
    return [
        {"name": "Born!", "date": birthdate.strftime("%Y-%m-%d"), "category": "personal", "emoji": "👶"},
        {"name": "Started school", "date": birthdate.replace(year=birthdate.year + 5).strftime("%Y-%m-%d"), "category": "education", "emoji": "🎒"},
        {"name": "High school", "date": birthdate.replace(year=birthdate.year + 14).strftime("%Y-%m-%d"), "category": "education", "emoji": "📚"},
        {"name": "Graduated college", "date": birthdate.replace(year=birthdate.year + 22).strftime("%Y-%m-%d"), "category": "education", "emoji": "🎓"},
        {"name": "First job", "date": birthdate.replace(year=birthdate.year + 23).strftime("%Y-%m-%d"), "category": "career", "emoji": "💼"},
    ]

def main():
    parser = argparse.ArgumentParser(
        description="📅 Life Calendar — Visualize your life as a grid of weeks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  life-calendar --birthdate 1995-03-15
  life-calendar --birthdate 1990-07-20 --expectancy 90
  life-calendar --birthdate 2000-01-01 --stats
  life-calendar --birthdate 1995-03-15 --add-milestone "Got married" 2020-06-15 family
  life-calendar --birthdate 1995-03-15 --year-detail 25
  life-calendar --birthdate 1995-03-15 --no-color
        """
    )

    parser.add_argument("--birthdate", "-b", required=True,
                        help="Your birthdate in YYYY-MM-DD format")
    parser.add_argument("--expectancy", "-e", type=int, default=DEFAULT_LIFE_EXPECTANCY,
                        help=f"Life expectancy in years (default: {DEFAULT_LIFE_EXPECTANCY})")
    parser.add_argument("--stats", "-s", action="store_true",
                        help="Show detailed life statistics")
    parser.add_argument("--year-detail", "-y", type=int,
                        help="Show detailed view of a specific year of life")
    parser.add_argument("--add-milestone", nargs=3, metavar=("NAME", "DATE", "CATEGORY"),
                        help="Add a milestone (date format: YYYY-MM-DD)")
    parser.add_argument("--list-milestones", action="store_true",
                        help="List all milestones")
    parser.add_argument("--sample-milestones", action="store_true",
                        help="Load sample milestones")
    parser.add_argument("--milestones-file", type=str,
                        help="Path to custom milestones JSON file")
    parser.add_argument("--no-color", action="store_true",
                        help="Disable colored output")
    parser.add_argument("--compact", action="store_true",
                        help="Use compact cell rendering")
    parser.add_argument("--no-labels", action="store_true",
                        help="Hide year labels")
    parser.add_argument("--export", type=str,
                        help="Export output to a file (text)")

    args = parser.parse_args()

    # Parse birthdate
    try:
        birthdate = datetime.strptime(args.birthdate, "%Y-%m-%d").date()
    except ValueError:
        print(f"Error: Invalid birthdate format '{args.birthdate}'. Use YYYY-MM-DD.", file=sys.stderr)
        sys.exit(1)

    if birthdate > date.today():
        print("Error: Birthdate cannot be in the future.", file=sys.stderr)
        sys.exit(1)

    use_color = not args.no_color and sys.stdout.isatty()

    # Load milestones
    if args.milestones_file:
        milestones = load_milestones(Path(args.milestones_file))
    else:
        milestones = load_milestones()

    if args.sample_milestones:
        milestones = create_sample_milestones(birthdate)

    # Handle add milestone
    if args.add_milestone:
        name, date_str, category = args.add_milestone
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            print(f"Error: Invalid date format '{date_str}'. Use YYYY-MM-DD.", file=sys.stderr)
            sys.exit(1)
        milestones = add_milestone(milestones, name, date_str, category)
        save_milestones(milestones)
        if use_color:
            print(f"{Color.GREEN}✓{Color.RESET} Added milestone: {name} ({date_str})")
        else:
            print(f"✓ Added milestone: {name} ({date_str})")
        return

    # Handle list milestones
    if args.list_milestones:
        if not milestones:
            print("No milestones found. Use --add-milestone or --sample-milestones to add some.")
            return
        if use_color:
            print(f"\n  {Color.BOLD}{Color.MAGENTA}Milestones:{Color.RESET}")
        else:
            print("\n  Milestones:")
        for m in milestones:
            emoji = m.get("emoji", "◆")
            if use_color:
                print(f"    {emoji} {Color.BOLD}{m['name']}{Color.RESET} — {m['date']} [{m.get('category', 'default')}]")
            else:
                print(f"    {emoji} {m['name']} — {m['date']} [{m.get('category', 'default')}]")
        return

    # Build output
    output_parts = []

    # Main grid
    grid = render_grid(
        birthdate,
        life_expectancy=args.expectancy,
        milestones=milestones,
        use_color=use_color,
        compact=args.compact,
        show_labels=not args.no_labels,
    )
    output_parts.append(grid)

    # Stats
    if args.stats:
        stats = render_stats(birthdate, args.expectancy, use_color=use_color)
        output_parts.append(stats)

    # Year detail
    if args.year_detail is not None:
        detail = render_year_detail(birthdate, args.year_detail, use_color=use_color)
        output_parts.append(detail)

    full_output = "\n".join(output_parts)

    # Export or print
    if args.export:
        # Strip ANSI codes for file export
        import re
        clean = re.sub(r'\033\[[0-9;]*m', '', full_output)
        with open(args.export, "w") as f:
            f.write(clean)
        if use_color:
            print(f"{Color.GREEN}✓{Color.RESET} Exported to {args.export}")
        else:
            print(f"✓ Exported to {args.export}")
    else:
        print(full_output)

if __name__ == "__main__":
    main()
