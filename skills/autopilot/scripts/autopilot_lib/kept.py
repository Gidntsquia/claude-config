"""The jobs on the kept build: the pictures of its gallery, and the merge on the user's yes."""

import html
import os
import shutil
import subprocess

from .captures import NO_TOOL, capture, phone_shot
from .checks import clean_checkout, copy_protected, failing, passed, results_md, run_checks
from .claude import at_work, note
from .criteria import load_criteria
from .files import changed_files, git, write, write_json
from .processes import run_command, served
from .wording import clip, flat

GALLERY_PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{name}: what it makes</title><style>
body{{margin:0;padding:0 0 40px;background:#fff;color:#111;font:18px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif}}
h1{{font-size:26px;margin:20px 16px 6px}}h2{{font-size:22px;margin:34px 16px 10px}}
p{{margin:0 16px 12px;overflow-wrap:anywhere}}.in{{margin:0 16px 14px;padding:12px 14px;background:#eef2f7;border-radius:10px;overflow-wrap:anywhere}}
.lab{{font-size:14px;font-weight:700;color:#555;margin:0 16px 4px;text-transform:uppercase}}
img{{display:block;width:100%;border-top:1px solid #ccc;border-bottom:1px solid #ccc}}.bad{{color:#b00020}}
</style></head><body><h1>{name}</h1>
{items}
</body></html>
"""


def merge(job, items):
    """merge the kept build into the target branch, run every check there, undo the merge when one fails"""
    run, st = job.run, job.st
    project, target, keep = st["project"], st["target"], st["kept"]
    blocked = _not_mergeable(project, target)
    if blocked:
        job.finish(f"blocked {blocked}")
        return
    _say_why(job, "")
    before = _before_the_merge(project, st["kept_sha"])
    if not _git_merge(job, before):
        return
    after = git(project, "rev-parse", "HEAD")
    note(f"m: merged {keep} into {target} at {after[:10]}; checks on {target}")
    with at_work(job.log), clean_checkout(st, "main", after) as cwd:
        copy_protected(run, cwd)
        results = run_checks(run, items, cwd, f"main.r{job.rnd}")
    if passed(results) == len(results):
        job.finish(f"ok {after}")
        return

    failed = f"{failing(results)} failed on {target} after the merge of {keep}"
    if _undo(project, before, after):
        now = f"the merge was undone ({target} is back at {before[:10]})"
        why = "the merge was undone because a check failed after it"
        outcome = f"undone {failed}"
    else:
        now = f"{target} moved after the merge, so the merge commit {after[:10]} is still there"
        why = f"a check failed after the merge, which is still on {target} because {target} changed meanwhile"
        outcome = f"blocked {failed}, and {now}"
    _write_account(
        job,
        f"After the merge of {keep} into {target} these checks failed on {target}; {now}.\n\n"
        f"{results_md(items, results)}\n",
    )
    _say_why(job, why)
    job.finish(outcome)


def _git_merge(job, before):
    """whether git took the kept build; when it did not, the job is finished with what stood in the way"""
    st = job.st
    project, target, keep = st["project"], st["target"], st["kept"]
    subject = f"autopilot {st['run']}: merge {keep} (the kept build)"
    done = subprocess.run(
        ["git", "merge", "--no-ff", "-m", subject, st["kept_sha"]],
        cwd=project,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if done.returncode == 0:
        return True
    conflicts = git(project, "diff", "--name-only", "--diff-filter=U")
    git(project, "merge", "--abort", check=False)
    said = (done.stdout + done.stderr).strip()
    _write_account(job, f"`git merge` of {keep} into {target} at {before[:10]} stopped:\n\n```\n{said}\n```\n")
    if conflicts:
        _say_why(job, f"the merge was undone because it had conflicts with {target}")
        job.finish(f"undone the merge of {keep} into {target} had conflicts")
    else:
        _say_why(job, "git refused the merge")
        job.finish(f"undone git refused the merge of {keep} into {target}: {clip(flat(said), 200)}")
    return False


def _write_account(job, text):
    write(os.path.join(job.run, "results", f"main.r{job.rnd}.md"), text)


def _not_mergeable(project, target):
    """why nothing can be merged now, or ''"""
    current = git(project, "branch", "--show-current")
    if current != target:
        return f"the project is on branch {current or 'none'}, not {target}"
    changed = changed_files(project)
    if changed:
        return f"{target} has {len(changed)} uncommitted change(s): {clip(changed[0], 60)}"
    return ""


def _before_the_merge(project, kept_sha):
    """the commit an undone merge goes back to: HEAD, or its first parent when a job that died had merged already"""
    head, *parents = git(project, "rev-list", "--parents", "-n", "1", "HEAD").split()
    return parents[0] if parents[1:] == [kept_sha] else head


def _undo(project, before, after):
    """take the merge back unless the branch changed since; returns whether it did"""
    edited = [line for line in changed_files(project) if not line.startswith("??")]
    if edited or before == after or git(project, "rev-parse", "HEAD") != after:
        return False
    git(project, "reset", "--hard", before)
    return True


def _say_why(job, reason):
    """why the kept build is not merged, as the report says it"""
    write(job.file("why"), reason)


def show_gallery(job, _items):
    """capture each gallery item on the kept build: its `run` command (if any), then a picture of its `screen`"""
    folder = os.path.join(job.run, "gallery")
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    _, gallery = load_criteria(job.run)
    with at_work(job.log), clean_checkout(job.st, "gal", job.st["kept_sha"]) as cwd:
        shown = [_gallery_item(job, number, item, folder, cwd) for number, item in enumerate(gallery, 1)]
    write_json(os.path.join(folder, "gallery.json"), shown)
    write(os.path.join(folder, "index.html"), _gallery_page(os.path.basename(job.st["project"]), shown))
    job.finish(f"{sum(1 for item in shown if item['pictures'])} of {len(shown)} captured")


def _gallery_item(job, number, item, folder, cwd):
    base = os.path.join(folder, str(number))
    env = dict(os.environ, AUTOPILOT_RUN_DIR=job.run)
    screen, serve, command = (str(item.get(key) or "").strip() for key in ("screen", "serve", "run"))
    taken, error = [], ""
    tool = phone_shot()
    with served(serve, screen, cwd, env, f"{base}.serve.txt") as unanswered:
        if command:
            code, stopped = run_command(command, cwd, env, f"{base}.run.txt")
            if code != 0:
                error = "the command that makes this output failed" + (f" ({stopped})" if stopped else "")
        error = unanswered or ("" if tool else NO_TOOL) or error
        if not error:
            taken, failure = capture(tool, base, screen, cwd)
            if failure:
                error = "no picture of this output could be taken"
                note(f"g: item {number}: {failure[-300:]}")
    return {"title": flat(item["title"]), "input": flat(item["input"]), "pictures": taken, "error": error}


def _gallery_page(name, shown):
    """per item its title, the input, then the output's pictures"""
    parts = []
    for item in shown:
        pictures = "\n".join(
            f'<img src="{html.escape(os.path.basename(path))}" alt="output">' for path in item["pictures"]
        )
        if not pictures:
            pictures = f'<p class="bad">No picture: {html.escape(item["error"])}</p>'
        parts.append(
            f"<h2>{html.escape(item['title'])}</h2>\n"
            f'<div class="lab">Input</div>\n<div class="in">{html.escape(item["input"])}</div>\n'
            f'<div class="lab">Output</div>\n{pictures}'
        )
    return GALLERY_PAGE.format(name=html.escape(name), items="\n".join(parts))
