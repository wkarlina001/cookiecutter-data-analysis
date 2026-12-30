"""Validate inputs before generating the project."""
import re
import sys

package_name = "{{ cookiecutter.package_name }}"

if not re.match(r"^[a-z_][a-z0-9_]*$", package_name):
    sys.stderr.write(
        f"\nERROR: '{package_name}' is not a valid Python package name.\n"
        "Use lowercase letters, digits, and underscores; must not start with a digit.\n"
    )
    sys.exit(1)
