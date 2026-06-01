#!/usr/bin/env python3
"""Generate weekly-staff-call.html from key milestone.md + template."""

import re
import json
import sys
import os
from datetime import date

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(SKILL_DIR)))
TEMPLATE_PATH = os.path.join(SKILL_DIR, "templates", "staff-call-template.html")
OUTPUT_PATH = os.path.join(PROJECT_DIR, "weekly-staff-call.html")

ICON_MAP = {
    "Go live": "🚀",
    "Req. lock": "🔑",
    "Req. Spec Sign off": "✍️",
    "MVP Design": "🎯",
    "MVP Finish": "🏆",
    "SIT": "🧪",
    "UAT": "✅",
}


def get_next_milestone_date(proj):
    """Return sort key: earliest milestone date >= today, or '9999' if none."""
    today = date.today().isoformat()
    best = "9999"
    for m in proj.get("milestones", []):
        d = m["date"]
        if d == "TBD":
            continue
        if d >= today and d < best:
            best = d
    return best


def parse_milestone_md(path):
    """Parse key milestone.md into CATEGORIES list."""
    with open(path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    categories = []
    current_cat = None
    current_proj = None
    in_milestones = False
    in_status = False

    for line in lines:
        stripped = line.strip()

        # Category header
        if stripped.startswith("## ") and not stripped.startswith("### "):
            if current_cat:
                categories.append(current_cat)
            name = stripped[3:]
            current_cat = {
                "id": name.lower().replace(" & ", "-").replace(" ", "-"),
                "name": name,
                "projects": [],
            }
            current_proj = None
            in_milestones = False
            in_status = False

        # Project header
        elif stripped.startswith("### "):
            raw = stripped[4:]
            # Extract name and assignee: "Project Name (Assignee)" or "Project Name（Assignee）"
            m = re.match(r"^(.+?)\s*[（(](.+?)[）)]\s*$", raw)
            if m:
                proj_name = m.group(1).strip()
                assignee = m.group(2).strip()
            else:
                proj_name = raw.strip()
                assignee = ""

            current_proj = {
                "name": proj_name,
                "assignee": assignee,
                "status": "Green",
                "milestones": [],
            }
            if current_cat:
                current_cat["projects"].append(current_proj)
            in_milestones = False
            in_status = False

        # Milestones section
        elif stripped == "#### Milestones":
            in_milestones = True
            in_status = False

        # Status section
        elif stripped == "#### Status":
            in_milestones = False
            in_status = True

        # Milestone item
        elif in_milestones and stripped.startswith("- ["):
            m = re.match(r"^-\s*\[(.+?)\]\s*(\S+):\s*(.+)$", stripped)
            if m and current_proj:
                mtype = m.group(1).strip()
                date = m.group(2).strip()
                title = m.group(3).strip()
                current_proj["milestones"].append({
                    "date": date,
                    "icon": ICON_MAP.get(mtype, "📌"),
                    "type": mtype,
                    "title": title,
                })

        # Status field
        elif in_status and stripped.startswith("- "):
            m = re.match(r"^-\s*(.+?):\s*(.+)$", stripped)
            if m and current_proj:
                key = m.group(1).strip()
                value = m.group(2).strip()
                if key == "status":
                    current_proj["status"] = value

    if current_cat:
        categories.append(current_cat)

    # Sort projects within each category by next milestone date
    for cat in categories:
        cat["projects"].sort(key=get_next_milestone_date)

    return categories


def generate(categories, template_path, output_path):
    """Inject CATEGORIES JSON into template and write output."""
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    json_str = json.dumps(categories, indent=2, ensure_ascii=False)
    # Format to match the original indentation style: 2 spaces, no trailing space
    json_block = "var CATEGORIES = " + json_str + ";"

    output = template.replace("{{CATEGORIES_JSON}}", json_block)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(output)

    return output_path


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJECT_DIR, "key milestone.md")
    output = sys.argv[2] if len(sys.argv) > 2 else OUTPUT_PATH

    if not os.path.exists(source):
        print(f"Error: source file not found: {source}")
        sys.exit(1)

    categories = parse_milestone_md(source)
    generate(categories, TEMPLATE_PATH, output)

    # Count stats
    total = sum(len(c["projects"]) for c in categories)
    green = sum(1 for c in categories for p in c["projects"] if p["status"] == "Green")
    yellow = sum(1 for c in categories for p in c["projects"] if p["status"] == "Yellow")
    red = sum(1 for c in categories for p in c["projects"] if p["status"] == "Red")
    review = sum(1 for c in categories for p in c["projects"])

    print(f"Staff Call Deck — Weekly Summary")
    print(f"")
    print(f"- Total projects: {total}")
    print(f"- Green: {green}, Yellow: {yellow}, Red: {red}")
    print(f"- Categories: {len(categories)}")
    print(f"")
    print(f"Staff call deck generated: {output}")


if __name__ == "__main__":
    main()
