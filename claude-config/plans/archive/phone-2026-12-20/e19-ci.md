GitHub's run of the newest version, pushed at 4:36:19 AM ET on December 19:

| System | Finished (AM ET) | Test time |
|---|---|---|
| Windows | 4:37:53 | 53.2 s |
| Linux | 4:37:54 | 35.7 s |
| Docker | 4:37:59 | 30.2 s |
| Mac | 4:38:08 | 60.0 s |
| Windows with Linux inside (WSL) | 4:38:21 | 33.2 s |

- Every system got its machine within 15 seconds of the push.
- Each one ran the same command, `test/run`, and it passed.
- The Linux one also passed the short tests under the Mac's older shell.
