# Consolidate scripts/ and templates/ into weekly-summary skill

## Motivation

Root-level `scripts/` and `templates/` directories were created before the project adopted the skill-based architecture pattern used by `timeline-render` and `milestone-check`. Consolidating removes a second layout convention and keeps each skill self-contained.

## Target structure

```
.claude/skills/weekly-summary/
├── SKILL.md
├── scripts/
│   ├── generate_staff_call.py      ← migrated from scripts/
│   └── generate_cockpit.py         ← migrated from scripts/
└── templates/
    ├── staff-call-template.html    ← migrated from templates/
    └── cockpit_template.html       ← migrated from templates/
```

Remove after migration:
- `scripts/` (3 files: `generate_cockpit.py`, `generate_staff_call.py`, `__init__.py`)
- `templates/` (2 files: `cockpit_template.html`, `staff-call-template.html`)

## Changes

### 1. Move files

| From | To |
|------|----|
| `scripts/generate_cockpit.py` | `.claude/skills/weekly-summary/scripts/generate_cockpit.py` |
| `scripts/generate_staff_call.py` | `.claude/skills/weekly-summary/scripts/generate_staff_call.py` |
| `templates/cockpit_template.html` | `.claude/skills/weekly-summary/templates/cockpit_template.html` |
| `templates/staff-call-template.html` | `.claude/skills/weekly-summary/templates/staff-call-template.html` |

### 2. Fix internal paths in scripts

**`generate_cockpit.py`** — Template path at line 276 uses `Path(__file__).parent.parent / 'templates'`. Since `scripts/../templates/` relationship is preserved, no change needed.

**`generate_staff_call.py`** — Lines 9-11 use `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` for project root. Rewrite to resolve paths relative to the skill directory:
- `TEMPLATE_PATH` → `os.path.join(SKILL_DIR, "templates", "staff-call-template.html")`
- `OUTPUT_PATH` stays at project root: walk up from `SKILL_DIR` to project root

### 3. Update `SKILL.md`

Add cockpit generation step (currently only staff call). Update all paths to reference `.claude/skills/weekly-summary/scripts/`.

### 4. Update external references

**`tests/test_cockpit_parser.py`** — Change `from scripts.generate_cockpit import ...` to import from the new location.

**`README.md`** — Update example commands to use new paths.

### 5. Clean up

Delete root `scripts/` and `templates/` directories.

## Scope

- Does NOT touch `timeline-render` (already uses skill-local layout)
- Does NOT touch `milestone-check` (already uses skill-local layout)
- Does NOT modify historical docs under `docs/superpowers/plans/`
