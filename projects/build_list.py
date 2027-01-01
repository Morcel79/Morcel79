"""Write README.md, one table that explains every project in this folder.

From this folder, run: python3 build_list.py
Python 3 only, nothing to install. Run it again after adding or changing a project.

Every project must have these three lines, each on one line, near the top of
its README.md. A project with no README keeps them near the top of its code file.

    Summary: what it does, in one sentence
    Needs: Python only, or the Arduino parts
    Status: what has really been tested, and what has not

If a line is missing, the script says where and leaves README.md unchanged.
"""
import re
import sys
from pathlib import Path

FIELDS = ("Summary", "Needs", "Status")
TOP_LINES = 30  # Only the top of a file counts, so code further down can't match.
# Allows a comment or list marker first, as in "// Needs: ..." or "- Needs: ...".
FIELD_LINE = re.compile(r"[\s/*#-]*(Summary|Needs|Status):\s*(\S.*)")

INTRO = """# Projects

<!-- Made by build_list.py. Edit the three lines in each project, not this page. -->

{count} small projects in Python and Arduino. The last column says what has really been
tested, and what has not.

| Project | What it does | What you need | Tested for real? |
|---|---|---|---|
"""


def read_fields(path):
    fields = {}
    for line in path.read_text(encoding="utf-8").splitlines()[:TOP_LINES]:
        match = FIELD_LINE.match(line)
        if match:
            name, value = match.groups()
            if name in fields:
                raise ValueError(f"{path.parent.name}/{path.name}: two {name} lines")
            fields[name] = value.strip()
    return fields


def describe(folder):
    """Return the three fields of one project, or raise ValueError."""
    readme = folder / "README.md"
    if readme.exists():
        files = [readme]
    else:
        files = sorted([*folder.glob("*.py"), *folder.glob("*.ino")])
    found = [(path, fields) for path in files if (fields := read_fields(path))]
    if len(found) > 1:
        names = " and ".join(path.name for path, _ in found)
        raise ValueError(f"{folder.name}: keep the three lines in one file, not {names}")
    fields = found[0][1] if found else {}
    missing = [name for name in FIELDS if name not in fields]
    if missing:
        raise ValueError(f"{folder.name}: missing {', '.join(missing)}")
    return fields


def build_page(root):
    folders = sorted(path for path in root.iterdir()
                     if path.is_dir() and path.name[0] not in "._")
    rows, problems = [], []
    for folder in folders:
        try:
            fields = describe(folder)
        except ValueError as error:
            problems.append(str(error))
            continue
        title = folder.name.replace("_", " ").capitalize()
        cells = [f"[{title}]({folder.name}/)"]
        cells += [fields[name].replace("|", "\\|") for name in FIELDS]
        rows.append("| " + " | ".join(cells) + " |\n")
    if problems:
        raise ValueError("\n".join(problems))
    return INTRO.format(count=len(rows)) + "".join(rows)


def main():
    root = Path(__file__).resolve().parent
    try:
        page = build_page(root)
    except ValueError as error:
        sys.exit(f"README.md was not changed. Fix these first:\n{error}")
    (root / "README.md").write_bytes(page.encode("utf-8"))
    print(f"Wrote README.md with {page.count('](')} projects.")


if __name__ == "__main__":
    main()
