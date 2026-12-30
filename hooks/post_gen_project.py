"""Post-generation steps: optional git init + friendly next-steps message."""
import subprocess

INIT_GIT = "{{ cookiecutter.init_git_repo }}" == "yes"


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
