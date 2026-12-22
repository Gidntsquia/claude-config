Sometimes GitHub has no free Mac and cancels the job before it starts. Today that happened on four pull requests:

| Pull request | No Mac, cancelled | Restarted by | Then |
|---|---|---|---|
| 14 | 12:23 PM and 12:38 PM | the automation, twice | passed on try 3 |
| 15 | 1:18 PM | the automation | passed on try 2 |
| 16 | 2:58 PM | the automation | passed on try 2 |
| 17 | 3:31 PM | the automation | passed on try 2 |

Each run stayed red until its Mac tests had passed. Runs that failed inside a test were not restarted.
