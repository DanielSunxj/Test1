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
            for ms in proj['milestones']:
                js_milestones.append({
                    'date': ms['date'],
                    'icon': ms['icon'],
                    'type': ms['type'],
                    'title': ms['title']
                })
            js_projects.append({
                'name': proj['name'],
                'assignee': proj['assignee'],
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
