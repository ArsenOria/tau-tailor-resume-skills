"""Audit proposed resume edits against the same source role or section."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re


ROLE = re.compile(r"^(?:#{1,6}\s+|Role:\s+)?([^|]+)\|([^|]+)\|([^|]+)$", re.I)
BULLET = re.compile(r"^(?:[-*+•]\s+|\d+[.)]\s+)")
SECTION = re.compile(r"^(?:#{1,6}\s*)?(experience|work history|employment|professional experience|summary|skills|education|projects|certifications|contact):?$", re.I)
EXPERIENCE = {"experience", "work history", "employment", "professional experience"}
TOOLS = (
    "SQL", "MySQL", "PostgreSQL", "NoSQL", "Python", "Java", "JavaScript", "TypeScript", "R",
    "C++", "C#", "Excel", "Google Sheets", "Power BI", "Tableau", "Looker", "dbt", "Snowflake",
    "BigQuery", "Git", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Salesforce", "Figma",
    "Jira", "SAP", "React",
)
TOOL_PATTERNS = {
    tool: re.compile(r"(?<![\w+#])" + re.escape(tool) + r"(?![\w+#])", re.I) for tool in TOOLS
}
QUANTITY = re.compile(
    r"(?<!\w)(?:[$€£]\s*)?\d+(?:[,.]\d+)*(?:\s*%|\+|\s*[x×](?!\w)|"
    r"\s+(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|users?|clients?|customers?|"
    r"employees?|projects?|teams?|people|records?|reports?|dashboards?|tickets?|points?)\b)?",
    re.I,
)


@dataclass(frozen=True)
class Entry:
    line_no: int
    raw: str
    claim: str
    section: str
    role: tuple
    header: bool

    @property
    def scope(self):
        return self.section, self.role


def normal(text):
    return " ".join(text.casefold().split())


def parse(text):
    entries = []
    section = "contact"
    role = ()
    for line_no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        section_match = SECTION.fullmatch(line)
        if section_match:
            section = section_match[1].casefold()
            if section in EXPERIENCE:
                section = "experience"
            role = ()
            continue
        role_match = ROLE.fullmatch(line) if not BULLET.match(line) else None
        if role_match and all(part.strip() for part in role_match.groups()):
            section = "experience"
            role = tuple(normal(part) for part in role_match.groups())
            entries.append(Entry(line_no, raw, line, section, role, True))
            continue
        # An unknown heading within Experience ends the previous role's scope.
        if line.startswith("#") and section == "experience":
            role = ()
        claim = BULLET.sub("", line)
        entries.append(Entry(line_no, raw, claim, section, role, False))
    return entries


def tokens(pattern, claim):
    return {normal(m.group()) for m in pattern.finditer(claim)}


def tool_names(claim):
    return {tool for tool, pattern in TOOL_PATTERNS.items() if pattern.search(claim)}


def unsupported(entry, candidates):
    if entry.header:
        return "Employer, role or dates absent as a source header"
    if entry.section == "experience" and not entry.role:
        return "Experience line needs a role, employer and dates header"
    known_tools = set().union(*(tool_names(old.claim) for old in candidates))
    known_quantities = set().union(*(tokens(QUANTITY, old.claim) for old in candidates))
    new_tools = sorted(tool_names(entry.claim) - known_tools)
    new_quantities = sorted(tokens(QUANTITY, entry.claim) - known_quantities)
    notes = []
    if new_quantities:
        notes.append("Quantity or unit absent in this scope: " + ", ".join(new_quantities))
    if new_tools:
        notes.append("Tool absent in this scope: " + ", ".join(new_tools))
    if not notes:
        notes.append("Changed claim or metric context needs source review")
    return ". ".join(notes)


def audit(master, draft):
    scopes = defaultdict(list)
    for entry in master:
        scopes[entry.scope].append(entry)
    for entry in draft:
        candidates = scopes[entry.scope]
        if entry.section == "experience" and not entry.role:
            yield entry, None, unsupported(entry, candidates)
            continue
        def matches(old):
            if old.header != entry.header:
                return False
            if entry.header:
                return True  # Scope preserves the complete role, organization and dates.
            return normal(old.claim) == normal(entry.claim)
        exact = next((old for old in candidates if matches(old)), None)
        yield entry, exact, "Matched source wording" if exact else unsupported(entry, candidates)


def cell(value):
    return escape(value, quote=False).replace("\\", "&#92;").replace("|", "&#124;").replace("`", "&#96;").replace("*", "&#42;").replace("_", "&#95;").replace("[", "&#91;").replace("]", "&#93;")


def render(master, draft):
    if not master:
        raise ValueError("Master resume has no claim lines")
    if not draft:
        raise ValueError("Draft resume has no claim lines")
    rows = [
        "# Resume wording audit",
        "",
        "| Draft line | Status | Source or review note |",
        "| --- | --- | --- |",
    ]
    for entry, exact, note in audit(master, draft):
        witness = f"L{exact.line_no}: {cell(exact.raw)}" if exact else cell(note)
        status = "Matched" if exact else "Review"
        rows.append(f"| L{entry.line_no}: {cell(entry.raw)} | {status} | {witness} |")
    rows += [
        "",
        "Matched rows preserve wording in the same scope. Check every Review row against the original before using the draft.",
    ]
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("draft", type=Path)
    args = parser.parse_args()
    try:
        master = parse(args.master.read_text(encoding="utf-8-sig"))
        draft = parse(args.draft.read_text(encoding="utf-8-sig"))
        report = render(master, draft)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(report)


if __name__ == "__main__":
    main()
