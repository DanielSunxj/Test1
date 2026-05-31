import pytest
from scripts.generate_cockpit import normalize_project_title, parse_cockpit, parse_milestone, render_cockpit


def test_normalize_strips_english_owner_suffix():
    assert normalize_project_title("Super Agent (GL)") == "Super Agent"


def test_normalize_strips_chinese_owner_suffix():
    assert normalize_project_title("KMP Migration - Ops Feature（Alex）") == "KMP Migration - Ops Feature"


def test_normalize_preserves_internal_parentheses():
    assert normalize_project_title("ESS sunset (Alex,GL)") == "ESS sunset"


def test_normalize_no_suffix():
    assert normalize_project_title("AI Editor") == "AI Editor"


def test_normalize_strips_trailing_spaces():
    assert normalize_project_title("  Super Agent (GL)  ") == "Super Agent"


def test_render_cockpit_html(tmp_path):
    cockpit_md = tmp_path / "project-cockpit.md"
    cockpit_md.write_text("""# Project Cockpit

## Test

### Test Project
- owner: Alice
- collaborating_teams: QA
- status: Yellow
- last_updated: 2026-05-31
- summary: Test summary.
- this_week: Did stuff.
- next_week: Will do stuff.
- current_phase: Build
- next_milestone: Go live | 2026-10-12
- top_risk: Some risk
- dependency: Some dep
- support_needed: Need help
- confidence: Medium
- weekly_review: Yes
""", encoding='utf-8')

    milestone_md = tmp_path / "key milestone.md"
    milestone_md.write_text("""# Key Milestones

## Test

### Test Project (Alice)
- [里程碑][Go live] 2026-10-12: Go live
""", encoding='utf-8')

    output = tmp_path / "project-cockpit.html"
    warnings = render_cockpit(str(cockpit_md), str(milestone_md), str(output))

    assert output.exists()
    html = output.read_text(encoding='utf-8')
    assert 'Test Project' in html
    assert 'status-yellow' in html
    assert 'Test summary.' in html
    assert 'Some risk' in html
    assert 'Some dep' in html
    assert 'Need help' in html
    assert len(warnings) == 0
