#!/usr/bin/env python3
"""
Parse project-cockpit.md and key milestone.md, join by normalized project title,
and render project-cockpit.html.
"""

import re
import sys
from datetime import datetime, timedelta
from pathlib import Path


TODAY = datetime.now().date()
STALE_THRESHOLD = timedelta(days=7)

# Timeline range: Jun 2026 - Mar 2027 (10 months)
TIMELINE_START = datetime(2026, 6, 1).date()
TIMELINE_MONTHS = 10

MILESTONE_ICON_MAP = {
    'Go live': 'go-live',
    'MVP Design': 'mvp-design',
    'Req. lock': 'req-lock',
    'Req. Spec Sign off': 'req-spec',
    'MVP Finish': 'mvp-finish',
    'SIT': 'sit',
    'UAT': 'uat',
}


def normalize_project_title(h3_text):
    """Strip trailing owner suffix in English or Chinese parentheses."""
    h3_text = h3_text.strip()
    m = re.match(r'^(.+?)\s*[（(][^）)]+[）)]\s*$', h3_text)
    if m:
        return m.group(1).strip()
    return h3_text


def parse_cockpit(filepath):
    """Parse project-cockpit.md into list of project dicts."""
    projects = []
    current_category = None
    current_project = None
    file_lines = Path(filepath).read_text(encoding='utf-8').splitlines()

    for line in file_lines:
        stripped = line.strip()

        if stripped.startswith('## ') and not stripped.startswith('### '):
            current_category = stripped[3:].strip()
            current_project = None
            continue

        if stripped.startswith('### '):
            title = stripped[4:].strip()
            current_project = {
                'raw_title': title,
                'normalized_title': normalize_project_title(title),
                'category': current_category or '',
                'owner': '',
                'collaborating_teams': '',
                'status': 'Green',
                'last_updated': '',
                'summary': '',
                'this_week': '',
                'next_week': '',
                'current_phase': '',
                'next_milestone': '',
                'top_risk': '',
                'dependency': '',
                'support_needed': '',
                'confidence': 'High',
                'weekly_review': 'No',
            }
            projects.append(current_project)
            continue

        if current_project and stripped.startswith('- ') and ': ' in stripped:
            key, _, value = stripped[2:].partition(': ')
            key = key.strip()
            value = value.strip()
            if key in current_project:
                current_project[key] = value

    return projects


def parse_milestone(filepath):
    """Parse key milestone.md into list of project dicts with milestones."""
    projects = []
    current_category = None
    current_project = None
    file_lines = Path(filepath).read_text(encoding='utf-8').splitlines()

    for line in file_lines:
        stripped = line.strip()

        if stripped.startswith('## ') and not stripped.startswith('### '):
            current_category = stripped[3:].strip()
            current_project = None
            continue

        if stripped.startswith('### '):
            header = stripped[4:].strip()
            m = re.match(r'^(.+?)\s*[（(](.+?)[）)]\s*$', header)
            if m:
                project_name = m.group(1).strip()
                assignee = m.group(2).strip()
            else:
                project_name = header
                assignee = ''
            current_project = {
                'raw_title': header,
                'normalized_title': normalize_project_title(header),
                'name': project_name,
                'assignee': assignee,
                'category': current_category or '',
                'milestones': [],
            }
            projects.append(current_project)
            continue

        if current_project and stripped.startswith('- [里程碑]'):
            m = re.match(r'^-\s*\[里程碑\]\[(.+?)\]\s*(\S+):\s*(.+)$', stripped)
            if m:
                milestone_type = m.group(1)
                date_str = m.group(2)
                title = m.group(3).strip()
                current_project['milestones'].append({
                    'type': milestone_type,
                    'date': date_str,
                    'title': title,
                })

    return projects


def join_cockpit_and_milestone(cockpit_projects, milestone_projects):
    """Join by normalized title. Returns list of merged dicts."""
    milestone_by_title = {p['normalized_title']: p for p in milestone_projects}
    joined = []

    for cp in cockpit_projects:
        mp = milestone_by_title.get(cp['normalized_title'])
        entry = dict(cp)
        if mp:
            entry['milestones'] = mp['milestones']
            entry['milestone_raw_title'] = mp['raw_title']
            entry['timeline_matched'] = True
        else:
            entry['milestones'] = []
            entry['milestone_raw_title'] = ''
            entry['timeline_matched'] = False
        joined.append(entry)

    return joined


def is_stale(last_updated_str):
    """Check if last_updated is older than 7 days."""
    try:
        updated = datetime.strptime(last_updated_str, '%Y-%m-%d').date()
        return (TODAY - updated) > STALE_THRESHOLD
    except (ValueError, TypeError):
        return True


def sort_projects(projects):
    """Sort by management priority: Red > Yellow > Green, then stale/dependency."""
    status_order = {'Red': 0, 'Yellow': 1, 'Green': 2}

    def sort_key(p):
        status_rank = status_order.get(p.get('status', 'Green'), 2)
        has_blocker = 1 if p.get('top_risk', '') and p['top_risk'] != 'None' else 0
        has_dep = 1 if p.get('dependency', '') and p['dependency'] != 'None' else 0
        stale = 1 if is_stale(p.get('last_updated', '')) else 0
        return (status_rank, -has_blocker, -has_dep, -stale)

    return sorted(projects, key=sort_key)


def date_to_percent(date_str):
    """Convert YYYY-MM-DD to percentage position in timeline."""
    try:
        d = datetime.strptime(date_str, '%Y-%m-%d').date()
        total_days = (TIMELINE_START + timedelta(days=TIMELINE_MONTHS * 30)) - TIMELINE_START
        elapsed = d - TIMELINE_START
        pct = (elapsed.days / total_days.days) * 100
        return max(0, min(95, pct))
    except (ValueError, TypeError):
        return None


def render_summary_chips(projects):
    """Render summary bar chips."""
    green = sum(1 for p in projects if p.get('status') == 'Green')
    yellow = sum(1 for p in projects if p.get('status') == 'Yellow')
    red = sum(1 for p in projects if p.get('status') == 'Red')
    review = sum(1 for p in projects if p.get('weekly_review') == 'Yes')

    chips = []
    chips.append(f'<div class="summary-chip chip-green"><span class="dot"></span>{green} Green</div>')
    chips.append(f'<div class="summary-chip chip-yellow"><span class="dot"></span>{yellow} Yellow</div>')
    chips.append(f'<div class="summary-chip chip-red"><span class="dot"></span>{red} Red</div>')
    chips.append(f'<div class="summary-chip chip-review"><span class="dot"></span>{review} Weekly Review</div>')
    return '\n        '.join(chips)


def render_card(p):
    """Render a single project card HTML."""
    status = p.get('status', 'Green')
    status_class = f'status-{status.lower()}'

    risk_val = p.get('top_risk', '') or 'None'
    dep_val = p.get('dependency', '') or 'None'
    support_val = p.get('support_needed', '') or 'None'

    risk_cls = 'risk' if risk_val and risk_val != 'None' else ''
    dep_cls = 'dep' if dep_val and dep_val != 'None' else ''
    support_cls = 'support' if support_val and support_val != 'None' else ''

    return f'''<div class="project-card">
        <div class="card-header">
            <div>
                <div class="card-title">{p.get('raw_title', '')}</div>
                <div class="card-meta">Owner: {p.get('owner', '')} · Teams: {p.get('collaborating_teams', '')}</div>
            </div>
            <span class="status-badge {status_class}">{status}</span>
        </div>
        <div class="card-body">
            <div class="card-summary">{p.get('summary', '')}</div>
            <div class="card-grid">
                <div class="card-section">
                    <div class="card-section-label">This Week</div>
                    <div class="card-section-value">{p.get('this_week', '')}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Next Week</div>
                    <div class="card-section-value">{p.get('next_week', '')}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Next Milestone</div>
                    <div class="card-section-value">{p.get('next_milestone', '')}</div>
                </div>
            </div>
            <div class="card-grid">
                <div class="card-section">
                    <div class="card-section-label">Top Risk</div>
                    <div class="card-section-value {risk_cls}">{risk_val}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Dependency</div>
                    <div class="card-section-value {dep_cls}">{dep_val}</div>
                </div>
                <div class="card-section">
                    <div class="card-section-label">Support Needed</div>
                    <div class="card-section-value {support_cls}">{support_val}</div>
                </div>
            </div>
        </div>
        <div class="card-meta-bar">
            <span>Phase: {p.get('current_phase', '')}</span>
            <span>Confidence: {p.get('confidence', '')}</span>
            <span>Updated: {p.get('last_updated', '')}</span>
        </div>
    </div>'''


def render_timeline_rows(projects):
    """Render compact timeline rows for each project."""
    rows = []
    for p in projects:
        name = p.get('raw_title', '')
        milestones = p.get('milestones', [])

        markers_html = ''
        for ms in milestones:
            pct = date_to_percent(ms['date'])
            if pct is None:
                continue
            css_class = MILESTONE_ICON_MAP.get(ms['type'], 'unknown')
            markers_html += f'<div class="tl-marker {css_class}" title="{ms["type"]}: {ms["date"]}" style="left:{pct:.1f}%;"></div>'

        rows.append(f'''<div class="tl-row">
            <div class="tl-project-name" title="{name}">{name}</div>
            <div class="tl-timeline-area">{markers_html}</div>
        </div>''')

    return '\n        '.join(rows)


def render_warnings(joined_projects):
    """Render validation warnings."""
    warnings = []
    for p in joined_projects:
        if not p.get('timeline_matched'):
            warnings.append(f'Project "{p["raw_title"]}" has no matching timeline entry in key milestone.md.')

    if not warnings:
        return ''

    items = '\n'.join(f'    <li>{w}</li>' for w in warnings)
    return f'''<div class="warnings">
    <h3>Validation Warnings</h3>
    <ul>
{items}
    </ul>
</div>'''


def render_cockpit(cockpit_path, milestone_path, output_path):
    """Parse both files, join, sort, and render cockpit HTML."""
    cockpit_projects = parse_cockpit(cockpit_path)
    milestone_projects = parse_milestone(milestone_path)
    joined = join_cockpit_and_milestone(cockpit_projects, milestone_projects)
    sorted_projects = sort_projects(joined)

    # Read template
    template = Path(__file__).parent.parent / 'templates' / 'cockpit_template.html'
    html = template.read_text(encoding='utf-8')

    # Fill placeholders
    html = html.replace('{{SUMMARY_CHIPS}}', render_summary_chips(sorted_projects))
    html = html.replace('{{PROJECT_CARDS}}', '\n        '.join(render_card(p) for p in sorted_projects))
    html = html.replace('{{TIMELINE_ROWS}}', render_timeline_rows(sorted_projects))
    # Collect warning messages for validation output
    warning_messages = []
    for p in joined:
        if not p.get('timeline_matched'):
            warning_messages.append(f'Project "{p["raw_title"]}" has no matching timeline entry in key milestone.md.')

    warnings_html = render_warnings(sorted_projects)
    html = html.replace('{{WARNINGS}}', warnings_html)

    Path(output_path).write_text(html, encoding='utf-8')

    return warning_messages


if __name__ == '__main__':
    if len(sys.argv) != 4:
        print("Usage: python generate_cockpit.py <cockpit.md> <milestone.md> <output.html>")
        sys.exit(1)
    warnings = render_cockpit(sys.argv[1], sys.argv[2], sys.argv[3])
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  - {w}")
    print(f"Generated: {sys.argv[3]}")
