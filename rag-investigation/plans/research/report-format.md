# The REPORT A phone-screen format
Answers: what the REPORT A phone-screen report format requires; how to build and render phone screens with md2screens and phone-shot outside autopilot

Researched 2026-12-09 14:09 ET by the researcher subagent, read-only.

## Spec

- /home/jaxon/files/claude-config/docs/report-style.md lines 1-63; the approved example "REPORT A - 8 of 11" is at line 61.
- Each screen opens with `**Answer:**` and one plain sentence, then full sentences only, plain names, sources in `<!-- src: URL -->` comments, times in ET.
- The unattended report has at most 10 screens (/home/jaxon/files/claude-config/skills/autopilot/SKILL.md:40).
- Screens are PNGs 780 px wide, as tall as their lines, cut to one phone screen (844 css px). A long screen continues as a second picture under the same Answer.
- Text only: diagrams and charts do not fit the style.

## Building it outside an autopilot run

- Input: one screens-format Markdown file, header `# <label> — <date> — <title>`, one `##` per screen.
- Check: /home/jaxon/files/claude-config/local-tools/common/md2screens.py with `--check`.
- Render: /home/jaxon/files/claude-config/local-tools/common/phone-shot.sh `<out-base> screens <file.md>`, one picture per screen.
- `autopilot.sh report` works only on an autopilot run folder and is not used here.

## Example on disk

- /home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35/report/10.png, 780x692, 2026-12-08 16:47 ET.

## The user's words on it

- "The report you made here is good; I want this to be the base report style from now on for both the autopilot work flow and the planner/worker/evalautor one" (/home/jaxon/files/claude-config/plans/PLAN.md:6).

## Fit for this report

- About 80–120 words per screen fills one 844 px screen.
