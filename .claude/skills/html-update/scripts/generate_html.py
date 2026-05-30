#!/usr/bin/env python3
"""
从 key milestone.md 解析数据，生成 milestone.html 甘特图。
用法: python generate_html.py <milestone.md> [output.html]
"""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

# 里程碑类型到图标的映射
MILESTONE_ICONS = {
    'Go live': '🚀',
    'MVP Design': '🎯',
    'MVP 设计方案': '🎯',
    'Req. lock': '🔑',
    'Req. Spec Sign off': '✍️',
    'MVP Finish': '🏆',
    'SIT': '🧪',
    'UAT': '✅',
}

# English display names for legend
MILESTONE_DISPLAY_NAMES = {
    'MVP 设计方案': 'MVP Design',
}

def parse_markdown(filepath):
    """解析 key milestone.md，返回结构化数据"""
    categories = []
    current_category = None

    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    for line in lines:
        stripped = line.strip()

        # H2 → Category
        if stripped.startswith('## '):
            cat_name = stripped[3:].strip()
            current_category = {'name': cat_name, 'projects': []}
            categories.append(current_category)
            continue

        # H3 → Project
        if stripped.startswith('### ') and current_category is not None:
            header = stripped[4:].strip()
            # 解析 "Project Name (Assignee)" 或 "Project Name（Assignee）"
            # 同时支持英文括号和中文括号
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
            continue

        # - [里程碑][Type] Date: Title → Milestone
        if stripped.startswith('- [里程碑]') and current_category and current_category['projects']:
            # 格式: - [里程碑][Type] Date: Title
            m = re.match(r'^-\s*\[里程碑\]\[(.+?)\]\s*(\S+):\s*(.+)$', stripped)
            if m:
                milestone_type = m.group(1)
                date_str = m.group(2)
                title = m.group(3).strip()

                # 获取图标
                icon = MILESTONE_ICONS.get(milestone_type, '📌')

                current_category['projects'][-1]['milestones'].append({
                    'type': milestone_type,
                    'date': date_str,
                    'title': title,
                    'icon': icon
                })

    return categories


def build_html_data(categories):
    """构建 HTML 所需的数据结构"""
    today = datetime.now()
    total_projects = 0
    all_dates = []
    milestone_types_used = set()

    html_categories = []
    for cat in categories:
        html_projects = []
        for proj in cat['projects']:
            total_projects += 1
            milestones_json = []
            for ms in proj['milestones']:
                if ms['date'] == 'TBD':
                    continue  # TBD 不渲染
                milestones_json.append({
                    'date': ms['date'],
                    'icon': ms['icon'],
                    'type': ms['type'],
                    'title': ms['title']
                })
                milestone_types_used.add(ms['type'])
                try:
                    all_dates.append(datetime.strptime(ms['date'], '%Y-%m-%d'))
                except ValueError:
                    pass

            html_projects.append({
                'name': proj['name'],
                'assignee': proj['assignee'],
                'milestones': milestones_json
            })

        html_categories.append({
            'name': cat['name'],
            'projects': html_projects,
            'project_count': len(html_projects)
        })

    # 统计
    nearest_date = None
    if all_dates:
        future_dates = [d for d in all_dates if d >= today]
        if future_dates:
            nearest_date = min(future_dates)

    stats = {
        'total_projects': total_projects,
        'total_categories': len(categories),
        'nearest_date': nearest_date.strftime('%m%d') if nearest_date else '--',
        'time_span': '~11 months'
    }

    # 图例：显示所有已知类型（包括TBD日期的类型）
    legend_items = []
    seen_display_names = set()
    for ms_type, icon in MILESTONE_ICONS.items():
        display_name = MILESTONE_DISPLAY_NAMES.get(ms_type, ms_type)
        if display_name not in seen_display_names:
            legend_items.append({
                'icon': icon,
                'type': display_name
            })
            seen_display_names.add(display_name)

    return {
        'categories': html_categories,
        'stats': stats,
        'legend': legend_items,
        'today': today.strftime('%Y-%m-%d')
    }


def generate_task_row(project):
    """生成单个 task-row HTML"""
    assignee_attr = f' data-assignee="{project["assignee"]}"' if project['assignee'] else ''
    milestones_json = json.dumps(project['milestones'], ensure_ascii=False)

    return f'''                <div class="task-row"{assignee_attr}>
                    <div class="task-name">{project["name"]}</div>
                    <div class="task-timeline" data-milestones='{milestones_json}'></div>
                </div>'''


# Category CSS class 映射（与模板中的 .cat-xxx 对应）
CATEGORY_CSS_MAP = {
    'SSOT': 'cat-ssot',
    'Ontology': 'cat-ontology',
    'Knowledge Agent': 'cat-ka',
    'E2E Knowledge Eval': 'cat-eval',
}
DEFAULT_CSS_CLASS = 'cat-default'


def generate_category_section(cat):
    """生成 category section HTML"""
    css_class = CATEGORY_CSS_MAP.get(cat['name'], DEFAULT_CSS_CLASS)
    tasks_html = '\n'.join(generate_task_row(p) for p in cat['projects'])
    return f'''            <!-- {cat["name"]} -->
            <div class="category-section {css_class}">
                <div class="category-header" onclick="toggleCategory(this)">
                    <span class="category-name">{cat["name"]}<span class="category-badge">{cat["project_count"]} projects</span></span>
                    <span class="category-toggle">▼</span>
                </div>
{tasks_html}
            </div>'''


def generate_legend_items(legend):
    """生成 legend HTML"""
    return '\n'.join(
        f'            <div class="legend-item"><span>{item["icon"]}</span><span>{item["type"]}</span></div>'
        for item in legend
    )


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

    # 构建数据
    data = build_html_data(categories)

    # 生成 HTML
    print(f"Generating {output_path}...")
    html = template
    html = html.replace('{{STATS_TOTAL_PROJECTS}}', str(data['stats']['total_projects']))
    html = html.replace('{{STATS_TOTAL_CATEGORIES}}', str(data['stats']['total_categories']))
    html = html.replace('{{STATS_NEAREST_DATE}}', data['stats']['nearest_date'])
    html = html.replace('{{STATS_TIME_SPAN}}', data['stats']['time_span'])
    html = html.replace('{{LEGEND_ITEMS}}', generate_legend_items(data['legend']))
    html = html.replace('{{CATEGORIES}}', '\n'.join(generate_category_section(c) for c in data['categories']))
    html = html.replace('{{TODAY}}', data['today'])

    output_path.write_text(html, encoding='utf-8')
    print(f"Done! Open {output_path} in a browser")

    # 验收
    print("\n--- Verification ---")
    md_names = []
    for cat in categories:
        for proj in cat['projects']:
            md_names.append(proj['name'])

    # 从生成的 HTML 中提取项目名
    html_content = html
    html_names = re.findall(r'<div class="task-name">(.*?)</div>', html_content)

    print(f"Markdown projects: {len(md_names)}")
    print(f"HTML projects:     {len(html_names)}")

    if md_names == html_names:
        print("Verification passed: all project names match!")
    else:
        print("Verification failed: project names do not match!")
        for i, (m, h) in enumerate(zip(md_names, html_names)):
            if m != h:
                print(f"  Diff #{i+1}: MD=\"{m}\" vs HTML=\"{h}\"")
        # 列出多余的
        if len(md_names) > len(html_names):
            for m in md_names[len(html_names):]:
                print(f"  MD extra: \"{m}\"")
        elif len(html_names) > len(md_names):
            for h in html_names[len(md_names):]:
                print(f"  HTML extra: \"{h}\"")


if __name__ == '__main__':
    main()
