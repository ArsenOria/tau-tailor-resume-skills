<p align="center">
  <a href="https://get-tau.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Tau" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Tau - Tailor Resume to Job Description Claude Skills</h1>

<p align="center">Map job keywords to your source resume and audit each tailored bullet using open-source Claude skills from <a href="https://get-tau.com">Tau</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-tau-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://get-tau.com"><img alt="Tau" src="https://img.shields.io/badge/Tau-6d5dfb"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="Two Claude skills map keywords to resume evidence and flag changed claims. An illustrated Tau Pro workflow shows optional resume tailoring for LinkedIn Easy Apply."></p>

| Capability | Without <a href="https://get-tau.com">Tau</a> | With <a href="https://get-tau.com">Tau</a> |
| --- | :---: | :---: |
| Find required and preferred keywords with source resume lines | ✅ | ✅ |
| Check proposed resume bullets against the master resume | ✅ | ✅ |
| Optionally tailor your resume for each LinkedIn Easy Apply application (Pro and Max) | ❌ | ✅ |
| Submit approved Easy Apply applications from your LinkedIn account | ❌ | ✅ |
| Auto-submit matching LinkedIn Easy Apply applications (Pro and Max) | ❌ | ✅ |

You can run both Claude skills independently or alongside a Tau subscription. On Pro and Max, Tau can prepare a tailored resume for each LinkedIn Easy Apply application, using facts already in your resume. [Connect Tau](https://get-tau.com/pricing)

**Without the skill.** Highlight the posting&#x27;s required and preferred terms. Bring supported achievements to the top of each role and compare each proposed edit with the master resume.

**Subscription.** Starter ($49/month) supports up to 5 applications a day and 100 a month. Pro ($99/month) supports up to 10 a day and 300 a month and adds an optional tailored resume per application. You can enable Autopilot on Pro or Max to auto-submit LinkedIn Easy Apply applications that meet your minimum match score within your plan limit. Max ($199/month) includes Pro features, supports up to 15 applications a day and adds messages to hiring managers. The 5-day free trial requires a card and allows up to 5 applications a day. You approve each application by default.

**Connected source.** The skills read local files. Tau separately connects to your LinkedIn account for job search and applications. The skills have no API or MCP connection to Tau.

## Overview

Start with the posting and a master resume. Identify terms with support in the resume, then prioritize the achievements that matter to the role. Check the draft against the master before using it.

- [JD Keyword Gap](skills/jd-keyword-gap/SKILL.md) reports whether terms from the title, required and preferred sections, and tools have a literal match in the source resume.
- [Resume Bullet Tailor](skills/resume-bullet-tailor/SKILL.md) guides source-based edits and flags changes to claims, quantities, tools and role headers for review.

## Quick start

### Audit a data analyst resume against a posting

Run from the repository root with Python 3.9 or newer.

```sh
python3 skills/jd-keyword-gap/scripts/compare_keywords.py examples/master-resume.md examples/job-description.txt
python3 skills/resume-bullet-tailor/scripts/verify_resume.py examples/master-resume.md examples/proposed-resume.md
```

The [keyword gap report](examples/keyword-gap.md) finds direct evidence for SQL and Tableau. Production Python is weak because the source only mentions tutorials. The [wording audit](examples/resume-audit.md) accepts reordered bullets and flags a percentage used for a different metric, a new tool and quantity, and a result moved to another role.

### Run the installed audit

Copy [the master resume](examples/master-resume.md), [posting](examples/job-description.txt) and [proposed resume](examples/proposed-resume.md) to a working folder and open Claude Code there.

> Use the jd-keyword-gap skill with master-resume.md and job-description.txt. Return the complete Markdown report.

> Use the resume-bullet-tailor skill to audit master-resume.md and proposed-resume.md. Return the complete Markdown report.

Compare with the [examples and recorded Claude Code responses](examples/README.md).

## Install

### Install from an extracted copy

Download or clone this repository. Add the repository root as a local marketplace, then install the plugin. See the [example inputs and installed runs](examples/README.md).

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install tau-tailor-resume@tau-tailor-resume
```

### Install from GitHub

Run these at the Claude Code prompt. The marketplace adds both skills under one plugin.

```text
/plugin marketplace add ArsenOria/tau-tailor-resume-skills
/plugin install tau-tailor-resume@tau-tailor-resume
```

**Portable skill package.** For a client supporting individual skill uploads, zip one skill folder with this repository's LICENSE and NOTICE. Keep its SKILL.md, scripts and references together.

<details>
<summary>Update the skills</summary>

Pull the latest commit (or re-download), then refresh the marketplace and rerun the quick start to confirm the output still matches the examples.

```sh
claude plugin marketplace update tau-tailor-resume
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [JD Keyword Gap](skills/jd-keyword-gap/SKILL.md) | Which required and preferred terms already have evidence in my resume? | A table of terms, statuses and exact resume lines. |
| [Resume Bullet Tailor](skills/resume-bullet-tailor/SKILL.md) | Reorder the relevant bullets and check whether my draft adds unsupported claims. | A source-backed bullet workflow and a line-by-line draft audit. |

## What to export

| Task | Report or file |
| --- | --- |
| Map job requirements | [Job description with a title and grouped requirements](examples/job-description.txt) |
| Trace claims to original evidence | [Master resume as UTF-8 Markdown or text](examples/master-resume.md) |
| Audit a tailored resume | [Proposed resume in the same role and section structure](examples/proposed-resume.md) |

Export text from a PDF or word processor first if needed. Keep the master and draft separate. The scripts use one claim per line and preserve source line numbers.

## On your own or with <a href="https://get-tau.com">Tau</a>

**Local files.** Run the keyword comparison on your original files. Move supported achievements earlier within the relevant role. Use the wording audit to verify each draft line and manually resolve changed claims. Both skills work without a Tau account.

**Tau connector.** Tau can attach an optional tailored resume to each LinkedIn Easy Apply application on Pro and Max. It uses facts already in your resume and prioritizes the relevant ones. By default, you approve each application. Autopilot on Pro and Max can submit matches automatically at or above the minimum score you set, within the plan's daily limit. [Tau Easy Apply automation](https://get-tau.com/linkedin-easy-apply-automation)

### Connect <a href="https://get-tau.com">Tau</a>

1. Choose a [Tau plan](https://get-tau.com/pricing) and connect your account in Tau.
2. Provide your resume there and choose the tailoring option on Pro or Max.
3. Review the matching Easy Apply jobs, or set your Autopilot rules on an eligible plan.

See the [connection guide](connector/README.md) for what each workflow covers.

## Trust

The Python scripts operate on supplied text files and make no network requests. Keep private resumes out of public issues and examples. **LinkedIn disallows software that automates site activity. Using Tau involves automation and carries a risk that LinkedIn may restrict your account.** [LinkedIn Help](https://www.linkedin.com/help/linkedin/answer/a1341543)

See the [security policy](.github/SECURITY.md).

## Limits

The keyword report supports common English headings and tools. It checks literal evidence, so review compound requirements, duration and proficiency in the source. The draft audit checks wording in the same section and employment context. Review each rephrased claim for meaning, especially a number or tool used with a different outcome or responsibility.

## FAQ

<details>
<summary>How do I tailor my resume to a job description?</summary>

Start with the required qualifications. Match them to specific resume lines, then move the strongest supported achievements earlier within each role. Review edits against the master before applying.

</details>

<details>
<summary>What keywords should I add to my resume?</summary>

Use the employer's terms when they precisely describe your existing work. Treat weak evidence as a prompt to locate supporting details. Leave missing experience out until you can substantiate it.

</details>

<details>
<summary>How can I tailor resume bullets with AI?</summary>

Give the skill your original bullet and the job requirement it should address. Ask for a proposed edit with a source line. Confirm the responsibility, tool and result still mean the same thing.

</details>

<details>
<summary>How do I check that a tailored resume kept my facts?</summary>

Run the wording audit with the master and draft. Inspect every Review row against the original. Double-check qualifiers, dates, and which role and outcome each number describes.

</details>

<details>
<summary>Can Tau tailor my resume for each application?</summary>

Pro and Max offer optional tailoring for LinkedIn Easy Apply applications using facts already in your resume. Tau submits from your LinkedIn account. LinkedIn disallows site automation, so using Tau may lead to account restrictions.

</details>

## Sponsor <a href="https://get-tau.com">Tau</a>

Tau maintains these MIT-licensed skills. You can support the project by starring it or reporting a reproducible example of a missed or misclassified term.

## Contributing

When reporting a problem, include a fictional resume and job description, the command you ran, and the expected and actual output. Read the [verification guide](tests/README.md) for the test commands.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://get-tau.com">Tau</a> repositories

- [Tau LinkedIn Easy Apply Skills](https://github.com/ArsenOria/tau-linkedin-easy-apply-skills) — Prepare profile facts and answers for application forms.
- [Tau AI Job Match Skills](https://github.com/ArsenOria/tau-ai-job-match-skills) — Assess a whole role after reviewing the description.
- [Tau LinkedIn Job Search Skills](https://github.com/ArsenOria/tau-linkedin-job-search-skills) — Find roles to review and organize job-search steps.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://get-tau.com">Tau</a></p>
