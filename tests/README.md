# Verification

Run the repository checks from its root:

```sh
python3 -m unittest discover -s tests -v
python3 .github/scripts/validate_repo.py
```

The Python suite checks both scripts on Python 3.9 or newer, exact example outputs, malformed input, term and title boundaries, and context for quantities, tools and role dates. The eval cases exercise jobs and resumes in both Markdown and plain-text formats.

- Keyword gap [prompt](jd-keyword-gap/prompt.md), [expected report](jd-keyword-gap/expected.md) and [installed run](jd-keyword-gap/runs.md).
- Bullet tailor [prompt](resume-bullet-tailor/prompt.md), [expected audit](resume-bullet-tailor/expected.md) and [installed run](resume-bullet-tailor/runs.md).
