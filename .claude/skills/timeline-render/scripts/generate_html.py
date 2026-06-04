#!/usr/bin/env python3
"""
从 key milestone.md 解析数据，生成 milestone.html 甘特图。
用法: python generate_html.py <milestone.md> [output.html]
"""

import json
import re
import sys
from pathlib import Path

# 里程碑类型到图标的映射
MILESTONE_ICONS = {
    'Go live': '🚀',
    'MVP Design': '🎯',
    'Req. lock': '🔑',
    'Req. Spec Sign off': '✍️',
    'MVP Finish': '🏆',
    'SIT': '🧪',
    'UAT': '✅',
}

# Category CSS class 映射（与模板中的 .cat-xxx 对应）
CATEGORY_CSS_MAP = {
    'SSOT': 'cat-ssot',
    'Ontology': 'cat-ontology',
    'Knowledge Agent': 'cat-ka',
    'E2E Knowledge Eval': 'cat-eval',
}
DEFAULT_CSS_CLASS = 'cat-default'


def safe_int(val):
    try:
        return int(val)
    except (ValueError, TypeError):
        return None


# 类名 slug 化：用于生成 category id
def slugify(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def parse_markdown(filepath):
    """Parse key milestone.md, return structured data."""
    categories = []
    current_category = None
    current_section = None

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        stripped = line.strip()

        if stripped.startswith('## ') and not stripped.startswith('### '):
            cat_name = stripped[3:].strip()
            current_category = {'name': cat_name, 'projects': []}
            categories.append(current_category)
            current_section = None
            continue

        if stripped.startswith('### ') and current_category is not None:
            header = stripped[4:].strip()
            match = re.match(r'^(.+?)\s*[（(](.+?)[）)]\s*$', header)
            if match:
                project_name = match.group(1).strip()
                assignee = match.group(2).strip()
            else:
                project_name = header
                assignee = ''
            current_category['projects'].append({
                'name': project_name,
                'assignee': assignee,
                'milestones': []
            })
            current_section = None
            continue

        if stripped.startswith('#### Milestones'):
            current_section = 'milestones'
            continue

        if stripped.startswith('#### Status'):
            current_section = 'status'
            # Initialize status for current project
            if current_category and current_category['projects']:
                current_category['projects'][-1].setdefault('status', '')
            continue

        # Parse status line: - status: Green/Yellow/Red
        if current_section == 'status' and current_category and current_category['projects']:
            m = re.match(r'^-\s*status\s*:\s*(.+)$', stripped, re.IGNORECASE)
            if m:
                current_category['projects'][-1]['status'] = m.group(1).strip()
            continue

        if stripped.startswith('#### Tracking'):
            current_section = 'tracking'
            continue

        if stripped.startswith('#### Completion'):
            current_section = 'completion'
            continue

        # Only parse milestones under #### Milestones section
        if current_section == 'milestones' and current_category and current_category['projects']:
            m = re.match(r'^-\s*\[(.+?)\]\s*(\S+):\s*(.+)$', stripped)
            if m:
                milestone_type = m.group(1)
                date_str = m.group(2)
                title = m.group(3).strip()
                icon = MILESTONE_ICONS.get(milestone_type, '📌')
                current_category['projects'][-1]['milestones'].append({
                    'type': milestone_type,
                    'date': date_str,
                    'title': title,
                    'icon': icon
                })

        # Parse tracking entries under #### Tracking section
        if current_section == 'tracking' and current_category and current_category['projects']:
            project = current_category['projects'][-1]
            if 'tracking_entries' not in project:
                project['tracking_entries'] = []

            # Main tracking entry: - [Type] status: X | original: YYYY-MM-DD | current: YYYY-MM-DD | actual: Z
            m = re.match(r'^-\s*\[(.+?)\]\s*status:\s*(\S+)\s*\|\s*original:\s*(\S+)\s*\|\s*current:\s*(\S+)\s*\|\s*actual:\s*(\S+)$', stripped)
            if m:
                entry = {
                    'type': m.group(1),
                    'status': m.group(2),
                    'original': m.group(3),
                    'current': m.group(4),
                    'actual': m.group(5) if m.group(5) != '-' else None,
                    'delays': []
                }
                project['tracking_entries'].append(entry)
                continue

            # Delay sub-entry:   - delay#N: record_date | old_date → new_date | reason
            m = re.match(r'^\s*-\s*delay#(\d+):\s*(\S+)\s*\|\s*(\S+)\s*→\s*(\S+)\s*\|\s*(.*)$', stripped)
            if m and project['tracking_entries']:
                delay = {
                    'num': int(m.group(1)),
                    'recordDate': m.group(2),
                    'oldDate': m.group(3),
                    'newDate': m.group(4),
                    'reason': m.group(5).strip() if m.group(5).strip() else ''
                }
                project['tracking_entries'][-1]['delays'].append(delay)

        # Parse completion entries under #### Completion section
        if current_section == 'completion' and current_category and current_category['projects']:
            project = current_category['projects'][-1]
            if 'completion_entries' not in project:
                project['completion_entries'] = []

            # Main format: - [Type] status: X | date: YYYY-MM-DD | on_time: true/false | late_days: N
            # Extended format (future): ... | condition: value
            m = re.match(
                r'^-\s*\[(.+?)\]\s*status:\s*(\S+)\s*\|\s*date:\s*(\S+)\s*\|\s*on_time:\s*(\S+)\s*\|\s*late_days:\s*(\S+)'
                r'(?:\s*\|\s*condition:\s*(.*))?$',
                stripped
            )
            if m:
                entry = {
                    'type': m.group(1),
                    'status': m.group(2),
                    'date': m.group(3) if m.group(3) != '-' else None,
                    'on_time': True if m.group(4) == 'true' else (False if m.group(4) == 'false' else None),
                    'late_days': safe_int(m.group(5)) if m.group(5) not in ('-', '') else None,
                }
                condition = (m.group(6) or '').strip()
                if condition:
                    entry['condition'] = condition
                project['completion_entries'].append(entry)

    return categories


def build_milestone_data_js(categories):
    """构建 MILESTONE_DATA JS 代码块"""
    js_categories = []
    for cat in categories:
        css_class = CATEGORY_CSS_MAP.get(cat['name'], DEFAULT_CSS_CLASS)
        cat_id = slugify(cat['name'])

        js_projects = []
        for proj in cat['projects']:
            js_milestones = []
            type_counts = {}
            for ms in proj['milestones']:
                t = ms['type']
                type_counts[t] = type_counts.get(t, 0) + 1
                ms_copy = {
                    'date': ms['date'],
                    'icon': ms['icon'],
                    'type': ms['type'],
                    'title': ms['title']
                }
                tracking_entries = proj.get('tracking_entries', [])
                pos = type_counts[t] - 1
                matching_entries = [e for e in tracking_entries if e['type'] == t]
                if pos < len(matching_entries):
                    te = matching_entries[pos]
                    ms_copy['tracking'] = {
                        'status': te['status'],
                        'original': te['original'],
                        'current': te['current'],
                        'actual': te['actual'],
                        'delays': te['delays']
                    }
                # Attach completion data
                completion_entries = proj.get('completion_entries', [])
                c_pos = type_counts[t] - 1
                matching_completions = [e for e in completion_entries if e['type'] == t]
                if c_pos < len(matching_completions):
                    ce = matching_completions[c_pos]
                    comp = {
                        'status': ce['status'],
                        'date': ce.get('date'),
                        'on_time': ce.get('on_time'),
                        'late_days': ce.get('late_days'),
                    }
                    if ce.get('condition'):
                        comp['condition'] = ce['condition']
                    ms_copy['completion'] = comp
                js_milestones.append(ms_copy)
            js_projects.append({
                'name': proj['name'],
                'assignee': proj['assignee'],
                'status': proj.get('status', ''),
                'milestones': js_milestones
            })

        js_categories.append({
            'id': cat_id,
            'name': cat['name'],
            'className': css_class,
            'projects': js_projects
        })

    data_json = json.dumps(js_categories, indent=4, ensure_ascii=False)
    return 'var MILESTONE_DATA = ' + data_json + ';'


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_html.py <milestone.md> [output.html]")
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('milestone.html')

    if not input_path.exists():
        print(f"Error: {input_path} not found")
        sys.exit(1)

    # 读取模板
    script_dir = Path(__file__).parent
    template_path = script_dir.parent / 'templates' / 'milestone_template.html'
    if not template_path.exists():
        print(f"Error: template not found at {template_path}")
        sys.exit(1)

    template = template_path.read_text(encoding='utf-8')

    # 解析 markdown
    print(f"Parsing {input_path}...")
    categories = parse_markdown(input_path)
    total_projects = sum(len(cat['projects']) for cat in categories)
    print(f"  Found {len(categories)} categories, {total_projects} projects")

    # 构建 MILESTONE_DATA JS
    milestone_data_js = build_milestone_data_js(categories)

    # 生成 HTML
    print(f"Generating {output_path}...")
    html = template.replace('{{MILESTONE_DATA}}', milestone_data_js)
    output_path.write_text(html, encoding='utf-8')
    print(f"Done! Open {output_path} in a browser")

    # 验收
    print("\n--- Verification ---")
    md_names = []
    for cat in categories:
        for proj in cat['projects']:
            md_names.append(proj['name'])

    # Extract project names from the JSON data
    json_str = milestone_data_js.replace('var MILESTONE_DATA = ', '').rstrip(';')
    parsed = json.loads(json_str)
    html_names = [p['name'] for cat in parsed for p in cat.get('projects', [])]

    print(f"Markdown projects: {len(md_names)}")
    print(f"HTML projects:     {len(html_names)}")

    if md_names == html_names:
        print("Verification passed: all project names match!")
    else:
        print("Verification failed: project names do not match!")
        for i, (m, h) in enumerate(zip(md_names, html_names)):
            if m != h:
                print(f"  Diff #{i+1}: MD=\"{m}\" vs HTML=\"{h}\"")
        if len(md_names) > len(html_names):
            for m in md_names[len(html_names):]:
                print(f"  MD extra: \"{m}\"")
        elif len(html_names) > len(md_names):
            for h in html_names[len(md_names):]:
                print(f"  HTML extra: \"{h}\"")


if __name__ == '__main__':
    main()
