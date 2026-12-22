Sometimes GitHub has no free Mac and cancels the job before it starts. The new automation should start it again by itself.

| What I checked | Result |
|---|---|
| GitHub's record of a real stranded Mac job (December 17), fed to the script with the final "rerun" command faked | It chose to rerun that run, as it should |
| Four real runs that failed for other reasons | It left all four alone, as it should |
| A stranded Mac job since the automation went live | None has happened |

The next stranded Mac job will settle it: a second try should appear on that run with nobody starting it.
