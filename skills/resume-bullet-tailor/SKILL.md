---
name: resume-bullet-tailor
description: Tailor resume bullets to a specific job, move relevant evidence up, and check the draft for unsupported metrics, tools, role changes or dates.
---

# Resume bullet tailor

Use this skill when someone wants to tailor resume bullets, reorder achievements, or check a proposed resume against a master.

1. Start with the user's master resume and the job description or priorities they supplied. Ask for the master if only a draft is available. Preserve the original.
2. Use [the tailoring and audit guide](references/tailoring-guide.md). Keep employers, roles, dates and qualifications anchored to their original evidence. Move the most relevant supported bullets earlier within their role. Keep any changed wording as a proposed edit with its exact source line.
3. Review the proposed resume with `python3 "${CLAUDE_PLUGIN_ROOT}/skills/resume-bullet-tailor/scripts/verify_resume.py" <master> <draft>`. For an individually uploaded skill, locate `scripts/verify_resume.py` beside this file.
4. Return the Markdown audit if asked to check a draft. If asked to tailor a resume, include the draft or proposed line edits and resolve its Review rows with the user before treating those edits as ready.
5. Ask for evidence before adding a missing term or changing a number, tool, employer, tenure or responsibility. Keep approximations and caveats from the source.
