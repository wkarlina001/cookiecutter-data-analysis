"""Post-generation steps: trim to the chosen track, optional git init, next steps."""
import shutil
import subprocess
from pathlib import Path

PROJECT_TYPE = "{{ cookiecutter.project_type }}"
PKG = "src/{{ cookiecutter.package_name }}"
INIT_GIT = "{{ cookiecutter.init_git_repo }}" == "yes"

# Files/dirs that belong to only one track, removed when the other is chosen.
MODELLING_ONLY = [
    f"{PKG}/models",
    f"{PKG}/features",
    f"{PKG}/serve",
    f"{PKG}/visualization/model.py",
    "notebooks/1.0-example-eda.ipynb",
    "tests/test_validate.py",
    "tests/test_tracking.py",
    "tests/test_serve.py",
    "tests/test_serve_api.py",
    "Dockerfile",
    ".dockerignore",
    ".claude/agents/feature-engineer.md",
    ".claude/agents/model-builder.md",
    ".claude/commands/new-experiment.md",
]
ANALYSIS_ONLY = [
    f"{PKG}/analysis",
    f"{PKG}/visualization/trends.py",
    "notebooks/2.0-trends-and-insights.ipynb",
    "tests/test_analysis.py",
    ".claude/agents/trend-analyst.md",
    ".claude/commands/trends.md",
    ".claude/commands/segment.md",
    ".claude/commands/insight.md",
]


def _remove(paths):
    for rel in paths:
        p = Path(rel)
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()


if PROJECT_TYPE == "analysis":
    _remove(MODELLING_ONLY)
    print("  ✓ trimmed to analysis-only track")
elif PROJECT_TYPE == "modelling":
    _remove(ANALYSIS_ONLY)
    print("  ✓ trimmed to modelling-only track")


def run(cmd: str) -> bool:
    return subprocess.run(cmd, shell=True, capture_output=True).returncode == 0


if INIT_GIT:
    ok = run("git init -q")
    if ok:
        run("git add -A")
        # Best-effort commit; silently skips if git user.name/email is unset.
        run('git commit -q -m "Initial commit from data-analysis template"')
        print("  ✓ git repository initialized")

print(
    """
╭──────────────────────────────────────────────────────────────╮
│  Project ready: {project}
╰──────────────────────────────────────────────────────────────╯

Next steps:
  cd {repo}
  make setup            # create venv + install deps
  cp .env.example .env  # add any credentials
  make test             # verify the scaffold
  make eda              # launch Jupyter Lab

Then open in Claude Code and fill in CLAUDE.md -> Project Overview.
Custom agents (data-explorer, feature-engineer, model-builder,
report-writer) and commands (/eda, /new-experiment, /report, ...)
are ready in .claude/.
""".format(
        project="{{ cookiecutter.project_name }}",
        repo="{{ cookiecutter.repo_name }}",
    )
)
