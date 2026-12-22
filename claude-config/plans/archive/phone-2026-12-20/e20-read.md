| Part of the code | Planted faults found | Findings fixed | Left, with a reason |
|---|---|---|---|
| Assistant and helper servers | 3 of 3, on the second read | 47 | 15 |
| Autopilot, judge loop | 3 of 3 | 18 | 0 |
| Report writer | 3 of 3 | 18 | 7 |
| Run-agent | 3 of 3, on the second read | 35 | 19 |
| Local tools | 3 of 3 | 20 | 2 |
| Window control | 3 of 3 | 6 | 4 |
| Installer, status line | 3 of 3, on the second read | 19 | 0 |
| Weekly roundup | 3 of 3 | 10 | 8 |
| Restore, test speedup | 3 of 3 | 15 | 2 |
| Tests | 3 of 3 | 33 | 1 |

A read that missed a planted fault did not count: that part got new plants and a new reader.

I also opened ten of the worst places from before the cleanup, such as a 59-line comment, a 275-line function and functions typed out in two files. The fault is gone in all ten.
