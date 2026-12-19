"""The hidden subcommand `_job`: what a detached job does, by the letter its name starts with."""

import traceback

from .checker import check_build
from .claude import note
from .criteria import load_criteria
from .files import write
from .jobs import Job
from .kept import merge, show_gallery
from .runs import load
from .sessions import build, judge, set_directions

WORK = {"b": build, "k": check_build, "d": set_directions, "j": judge, "m": merge, "g": show_gallery}


def run_job(args):
    job = Job(args.rundir, load(args.rundir), args.job, int(args.round), int(args.attempt))
    code = 0
    try:
        items, _ = load_criteria(job.run)
        WORK[job.name[0]](job, items)
    except Exception as error:  # noqa: BLE001 - whatever went wrong belongs in the job's log
        note(f"{job.name}: stopped: {error}")
        traceback.print_exc()
        code = 1
    write(job.file("exit"), str(code))
    return ""
