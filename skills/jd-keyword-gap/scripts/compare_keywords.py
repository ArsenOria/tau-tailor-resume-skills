"""Compare a job description with local resume text and cite exact lines."""

import argparse
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re


TOOLS = {
    "SQL": ("SQL",), "PostgreSQL": ("PostgreSQL", "Postgres"), "MySQL": ("MySQL",),
    "Python": ("Python",), "R": ("R",), "C++": ("C++",), "C#": ("C#",),
    "Java": ("Java",), "JavaScript": ("JavaScript", "JS"), "TypeScript": ("TypeScript",),
    "Excel": ("Excel",), "Google Sheets": ("Google Sheets",),
    "Tableau": ("Tableau",), "Power BI": ("Power BI", "PowerBI"), "Looker": ("Looker",),
    "dbt": ("dbt",), "Snowflake": ("Snowflake",), "BigQuery": ("BigQuery",),
    "Git": ("Git",), "Docker": ("Docker",), "Kubernetes": ("Kubernetes", "K8s"),
    "AWS": ("AWS", "Amazon Web Services"), "Azure": ("Azure",),
    "GCP": ("GCP", "Google Cloud Platform"), "Salesforce": ("Salesforce",),
    "Figma": ("Figma",), "Jira": ("Jira",), "SAP": ("SAP",), "React": ("React",),
}
HEADINGS = {
    "must have": "Required", "required": "Required", "required qualifications": "Required",
    "requirements": "Required", "minimum qualifications": "Required",
    "preferred": "Preferred", "preferred qualifications": "Preferred",
    "nice to have": "Preferred", "desirable": "Preferred",
    "tools": "Tools", "technical tools": "Tools", "tech stack": "Tools",
}
OTHER_HEADINGS = {
    "about the role", "about us", "responsibilities", "what you'll do", "benefits",
    "compensation", "apply", "how to apply", "company", "location",
}
STOPWORDS = {"and", "for", "of", "the", "with", "in", "at", "a", "an"}
NEGATION = re.compile(r"\b(?:no|never|not|without|lack(?:s|ed|ing)?)\b", re.I)
WEAK = re.compile(r"\b(?:learning|learner|studying|introductory|familiar|exposure|tutori(?:al|als)|course(?:work|s)?|training|interested)\b", re.I)
QUALIFIER = re.compile(r"\b(?:\d+\s*\+?\s*(?:years?|months?)|advanced|expert|professional|production|commercial|certified)\b", re.I)
EMPLOYMENT = re.compile(r"^(?:[^|]+\|[^|]+\|[^|]*\b[12]\d{3}\b[^|]*$|(?:job )?title\s*:)", re.I)
BULLET = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)")


@dataclass(frozen=True)
class Term:
    name: str
    aliases: tuple
    group: str
    source: int
    qualified: bool = False


def literal_pattern(aliases):
    parts = [re.escape(value).replace(r"\ ", r"\s+") for value in aliases]
    return re.compile(r"(?<![\w+#&])(?:" + "|".join(parts) + r")(?![\w+#&])", re.I)


def tools_in(text):
    return [(name, aliases) for name, aliases in TOOLS.items() if literal_pattern(aliases).search(text)]


def requirement_terms(clause):
    tools = tools_in(clause)
    if tools:
        return tools
    wording = " ".join(clause.split()).strip(" .")
    if len(wording.split()) > 7:
        return []
    wording = re.sub(r"^(?:experience with|knowledge of|proficiency in|familiarity with)\s+", "", wording, flags=re.I)
    return [(wording, (wording,))] if wording else []


def title_terms(value, line_no):
    seen = set()
    for word in re.findall(r"[^\W\d_][\w+#-]*", value, re.UNICODE):
        key = word.casefold()
        if key in STOPWORDS or key in seen:
            continue
        seen.add(key)
        yield Term(word, (word,), "Title", line_no)


def extract(description):
    terms = {}
    group = None
    for line_no, line in enumerate(description, 1):
        content = BULLET.sub("", line.strip()).strip()
        heading = re.sub(r"^#{1,6}\s+", "", content).strip()
        if not heading:
            continue
        label, colon, rest = heading.partition(":")
        label = label.strip().casefold().replace("-", " ")
        if label in {"title", "job title", "role"} and colon:
            for term in title_terms(rest, line_no):
                terms.setdefault((term.group, term.name.casefold()), term)
            group = None
            continue
        if label in HEADINGS:
            group = HEADINGS[label]
            if not rest.strip():
                continue
            heading = rest.strip()
        elif re.match(r"^#\s+\S", content) and group is None and not colon and line_no <= 4 and label not in OTHER_HEADINGS:
            for term in title_terms(heading, line_no):
                terms.setdefault((term.group, term.name.casefold()), term)
            continue
        elif content.startswith("#") or label in OTHER_HEADINGS:
            group = None
            continue
        if group is None:
            continue
        alternative = re.search(r"\bor\b", heading, re.I)
        term_group = f"{group} (alternatives)" if alternative else group
        separator = r"\s*[,;]\s*|\s+(?:and|or)\s+" if tools_in(heading) else r"\s*[,;]\s*"
        for clause in re.split(separator, heading, flags=re.I):
            for name, aliases in requirement_terms(clause):
                # The full source line may qualify alternatives or parallel tools together.
                term = Term(name, aliases, term_group, line_no, bool(QUALIFIER.search(heading)))
                key = (term_group, name.casefold())
                if key not in terms or term.qualified and not terms[key].qualified:
                    terms[key] = term
    if not terms:
        raise ValueError("No keywords found. Use a Title line or Required, Preferred or Tools sections.")
    return terms.values()


def classify(term, resume):
    pattern = literal_pattern(term.aliases)
    weak = None
    for line_no, line in enumerate(resume, 1):
        if not pattern.search(line):
            continue
        for clause in re.split(r"[;.!?]\s+|\s+(?:but|however)\s+", line, flags=re.I):
            if not pattern.search(clause):
                continue
            if NEGATION.search(clause):
                continue
            evidence = (line_no, line)
            if (term.qualified or WEAK.search(clause) or clause.lower().lstrip().startswith("skills:")
                    or term.group == "Title" and not EMPLOYMENT.search(line)):
                if weak is None:
                    weak = evidence
                continue
            return "Covered", evidence
    return ("Weak", weak) if weak else ("Absent", None)


def cell(value):
    return escape(value, quote=False).replace("\\", "&#92;").replace("|", "&#124;").replace("`", "&#96;").replace("*", "&#42;").replace("_", "&#95;").replace("[", "&#91;").replace("]", "&#93;")


def read_lines(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not any(line.strip() for line in lines):
        raise ValueError(f"{path.name} is empty")
    return lines


def render(description, resume):
    rows = [
        "# Job description keyword gap",
        "",
        "| Group | Keyword | Status | JD line | Resume evidence |",
        "| --- | --- | --- | --- | --- |",
    ]
    terms = extract(description)
    for term in terms:
        status, evidence = classify(term, resume)
        source = f"L{evidence[0]}: {cell(evidence[1])}" if evidence else "—"
        rows.append(f"| {term.group} | {cell(term.name)} | {status} | L{term.source} | {source} |")
    rows += [
        "",
        "Covered means a direct text match. Review scope, proficiency and experience length before editing the resume.",
    ]
    if any(term.group.endswith("(alternatives)") for term in terms):
        rows.append("Alternative mentions share a job description line. Review that line to determine which options satisfy the requirement.")
    return "\n".join(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resume", type=Path)
    parser.add_argument("description", type=Path)
    args = parser.parse_args()
    try:
        report = render(read_lines(args.description), read_lines(args.resume))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    print(report)


if __name__ == "__main__":
    main()
