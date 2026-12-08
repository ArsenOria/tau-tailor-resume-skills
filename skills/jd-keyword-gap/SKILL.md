---
name: jd-keyword-gap
description: Compare a job description with a master resume, identify missing keywords, and check required and preferred tools against exact source lines.
---

# Job description keyword gap

Use this skill when someone wants a job description keyword gap or an evidence checklist before tailoring a resume.

1. Locate the user's master resume and job description as UTF-8 text or Markdown. For pasted text, save it locally with the original wording intact.
2. Review [supported headings and examples](references/keyword-matching.md). With an unstructured description, ask the user to confirm any section labels you add and keep an unedited copy of the posting.
3. In an installed plugin, invoke `python3 "${CLAUDE_PLUGIN_ROOT}/skills/jd-keyword-gap/scripts/compare_keywords.py" <resume> <job-description>`. For an individually uploaded skill, locate `scripts/compare_keywords.py` beside this file.
4. Return the report with every source line intact. Treat a weak or missing term as something to verify. Keep any extra interpretation outside the report.
5. If asked to edit wording, use only facts the user can substantiate. Review every proposed addition against the user's source.
