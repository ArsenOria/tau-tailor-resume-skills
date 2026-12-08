# Keyword matching

Pass the original master resume and job description as UTF-8 Markdown or plain text. Source line numbers include blank lines. The text shown in the report is escaped for the Markdown table.

## Job description format

Use one role title and one requirement per line. A title can be written as `Title: Data Analyst` or supplied as the first level-one Markdown heading. Use `Required`, `Preferred` and `Tools` as section headings. `Requirements`, `Minimum qualifications`, `Nice to have` and `Tech stack` also work. A heading can introduce a list or carry a short comma-separated inline list.

```text
Title: Data Analyst

Required:
- SQL
- Production Python
- Stakeholder communication

Preferred:
- Looker

Tools:
- Tableau
```

The parser recognizes a catalog of common tools, some explicit aliases such as Power BI and PowerBI, short literal requirements, and words from the title. It splits common parallel items on lines that name tools and labels lines containing “or” as alternatives. Read the original posting to resolve groups that mix required and alternative items. Split long requirements into separate bullets for review, keeping the original wording. Sections outside the documented format may need manual review.

## Read the statuses

- **Covered** shows the first direct non-negated text match. A role-title keyword needs a role header such as `Title:` or `Role | Employer | Dates` with a four-digit year. Title keywords are checked individually.
- **Weak** shows an unverified proficiency or duration requirement, learning or training language, or a match outside a recognized header for a title word. Read the source before promoting it into a claim.
- **Absent** means no usable mention was found. Negated claims supply no evidence.

The report supports review of résumé wording. It measures literal text evidence. Compare all requirements with the source, especially compound criteria, implicit equivalents, duration, proficiency, and relationship to a particular role.

[Harvard Mignone Center for Career Success](https://careerservices.fas.harvard.edu/resources/hes-create-impactful-resumes-and-cover-letters/) describes how to prioritize experience that matters to the employer and keep résumé language factual.
