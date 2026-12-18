#!/usr/bin/env python3
"""One long-lived Python for a test file (Linux): each `python3` the file's tests start, directly or through a
script or a stand-in, becomes a fork of this process in place of a new interpreter.

    server.py <folder>      <folder>/req is a fifo; a line on it is the pid of a waiting `python3` stand-in

The stand-in (written by test/helpers/pyhost.bash) sends its pid and reads its answer from the fifo
<folder>/r.<pid>, which this process makes. The fork takes the stand-in's arguments, environment and folder from
/proc/<pid>, opens its three standard streams from /proc/<pid>/fd, runs the program as `python3` would, and this
process answers with the exit status. The answer `F` means "not something this does" (an option it does not know,
a stream it cannot open): the stand-in then starts the real python3, so such a call is slower, never different.

The stand-in's standard output is the request fifo while it sends its pid; the fork waits until it is not.

Two streams are not the stand-in's own:
- standard input that is a socket cannot be opened again and is read as empty (test/run gives tests /dev/null);
- output to a file that was not opened for appending goes to <folder>/o.<pid> (standard error: e.<pid>) and the
  stand-in copies it out when the program has ended, because writing through a second opening of the file would
  leave the shell's own place in it behind.
"""
import atexit, errno, gc, hashlib, io, marshal, os, pickle, re, select, signal, stat, sys, threading, time, traceback, types

FLAGS = {"-I", "-B", "-u"}
# variables that change how an interpreter starts: a call that sets one goes to the real python3
START_VARS = ("PYTHONHOME", "PYTHONUTF8", "PYTHONHASHSEED", "PYTHONWARNINGS", "PYTHONSTARTUP",
              "PYTHONINSPECT", "PYTHONOPTIMIZE", "PYTHONDEBUG", "PYTHONVERBOSE", "PYTHONUNBUFFERED",
              "PYTHONDEVMODE", "PYTHONSAFEPATH", "PYTHONNOUSERSITE", "PYTHONUSERBASE", "PYTHONTRACEMALLOC",
              "PYTHONFAULTHANDLER", "PYTHONCOERCECLOCALE", "PYTHONBREAKPOINT", "PYTHONPLATLIBDIR")
LOCALE_VARS = ("LC_ALL", "LC_CTYPE", "LANG")
PRELOAD = ("json", "re", "argparse", "subprocess", "datetime", "pathlib", "hashlib", "html", "textwrap", "shutil",
           "tempfile", "glob", "collections", "importlib.util", "site", "unicodedata", "difflib", "math",
           "zoneinfo", "fnmatch", "shlex", "urllib.parse", "functools", "itertools", "runpy", "base64", "struct",
           "copy", "string", "random", "uuid", "csv", "html.parser", "statistics", "decimal", "fractions", "locale",
           "_strptime", "calendar", "pickle", "traceback", "io", "contextlib", "typing", "dataclasses", "enum")
PASS = 251          # the fork's exit status for "the real python3 takes this", with the file p.<pid> beside it
CODES = {}          # (path, mtime, size) -> compiled program, kept across calls
KEEP = [None]       # the folder that outlives this server (test/results/pyhost/<test file>): compiled programs, patterns
STOP = []           # filled by SIGTERM (pyhost_stop)
KNOWN = set()       # the keys of `re`'s cache that every fork starts with


def proc_args(pid):
    with open("/proc/%d/cmdline" % pid, "rb") as f:
        return [os.fsdecode(p) for p in f.read().split(b"\0")[:-1]]


def proc_env(pid):
    env = {}
    with open("/proc/%d/environ" % pid, "rb") as f:
        for item in f.read().split(b"\0"):
            if b"=" in item:
                k, v = item.split(b"=", 1)
                env[os.fsdecode(k)] = os.fsdecode(v)
    return env


def fdinfo(pid, n):
    info = {}
    with open("/proc/%d/fdinfo/%d" % (pid, n)) as f:
        for line in f:
            k, _, v = line.partition(":")
            info[k] = v.strip()
    return info


def open_stream(folder, pid, n):
    """The stand-in's stream n opened again (same pipe, terminal or file), or the file the stand-in copies out."""
    path = "/proc/%d/fd/%d" % (pid, n)
    st = os.stat(path)
    if n == 0:
        if stat.S_ISSOCK(st.st_mode):
            return os.open(os.devnull, os.O_RDONLY)
        fd = os.open(path, os.O_RDONLY)
        if stat.S_ISREG(st.st_mode):
            os.lseek(fd, int(fdinfo(pid, 0).get("pos", "0")), os.SEEK_SET)
        return fd
    if stat.S_ISSOCK(st.st_mode):
        raise OSError("stream %d is a socket" % n)
    if stat.S_ISREG(st.st_mode):
        if int(fdinfo(pid, n).get("flags", "0"), 8) & os.O_APPEND:
            return os.open(path, os.O_WRONLY | os.O_APPEND)
        copy = os.path.join(folder, "%s.%d" % ("o" if n == 1 else "e", pid))
        return os.open(copy, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
    return os.open(path, os.O_WRONLY)


def parse(args):
    """(isolated, unbuffered, no_bytecode, kind, value, rest) or None when the real python3 has to take the call."""
    i = 0
    while i < len(args) and args[i] in FLAGS:
        i += 1
    flags = args[:i]
    if i >= len(args):
        return None                                   # an interactive interpreter
    head = ("-I" in flags, "-u" in flags, "-B" in flags)
    a = args[i]
    if a == "-c":
        return head + ("code", args[i + 1], args[i + 2:]) if i + 1 < len(args) else None
    if a == "-":
        return head + ("stdin", None, args[i + 1:])
    if a.startswith("-"):
        return None
    return head + ("file", a, args[i + 1:])


def compiled(path):
    """The program's code, compiled once for as long as the file stays as it is."""
    st = os.stat(path)
    key = (os.path.realpath(path), st.st_mtime_ns, st.st_size)
    if key not in CODES:
        with open(path, "rb") as f:
            CODES[key] = kept(f.read(), path, KEEP[0])
    return CODES[key]


def kept(text, name, folder):
    """`compile`, its result kept in <folder> under a hash of this Python, the program's name and its text: check.py
    takes 43 ms to compile, and the same text compiles to the same code."""
    if folder is None or len(text) < 1000:
        return compile(text, name, "exec")
    raw = text if isinstance(text, bytes) else text.encode("utf-8", "replace")
    path = os.path.join(folder, "t." + hashlib.sha256(
        b"\0".join((sys.version.encode(), name.encode("utf-8", "replace"), raw))).hexdigest())
    try:
        with open(path, "rb") as f:
            return marshal.loads(f.read())
    except (OSError, ValueError, EOFError, TypeError):
        pass
    code = compile(text, name, "exec")
    put(path, marshal.dumps(code))
    return code


def put(path, data):
    """Write <path> whole or not at all."""
    try:
        with open("%s.%d" % (path, os.getpid()), "wb") as f:
            f.write(data)
        os.rename("%s.%d" % (path, os.getpid()), path)
    except OSError:
        pass


def keep_open(folder):
    """Take <folder> as the one that outlives this server; its oldest programs go when it holds more than 60."""
    try:
        os.makedirs(folder, exist_ok=True)
        old = sorted((os.stat(p).st_mtime, p) for p in (os.path.join(folder, n) for n in os.listdir(folder)))
        for _, p in old[:-60]:
            os.unlink(p)
        KEEP[0] = folder
    except OSError:
        pass


def known_patterns():
    """The patterns the last run of this test file compiled, as work for the time before the first call."""
    try:
        with open(os.path.join(KEEP[0], "patterns"), "rb") as f:
            return [p for p in pickle.load(f)][:300]
    except Exception:
        return []


def streams(unbuffered, strict, enc=None):
    enc = enc or sys.__stdout__.encoding
    err = "strict" if strict else sys.__stdout__.errors
    sys.stdin = sys.__stdin__ = io.TextIOWrapper(io.BufferedReader(io.FileIO(0, "r", closefd=False)),
                                                 encoding=enc, errors="strict" if strict else sys.__stdin__.errors)
    sys.stdout = sys.__stdout__ = io.TextIOWrapper(io.BufferedWriter(io.FileIO(1, "w", closefd=False)),
                                                   encoding=enc, errors=err,
                                                   line_buffering=unbuffered or os.isatty(1),
                                                   write_through=unbuffered)
    sys.stderr = sys.__stderr__ = io.TextIOWrapper(io.BufferedWriter(io.FileIO(2, "w", closefd=False)),
                                                   encoding=enc, errors="backslashreplace", line_buffering=True,
                                                   write_through=True)


def patterns(folder):
    """Leave the regular expressions this program compiled for the next ones: compiling them was most of the
    time of a program with many (check.py: 121 of them, 30 of its 50 ms). The server compiles them once more and
    every later fork starts with them in `re`'s own cache, which is all that changes."""
    try:
        new = [k for k in getattr(re, "_cache", {}) if k not in KNOWN and isinstance(k[1], (str, bytes))]
        if new:
            with open(os.path.join(folder, "x.%d" % os.getpid()), "wb") as f:
                pickle.dump([(k[1], int(k[2])) for k in new], f)
    except Exception:
        pass


def learn(folder, child):
    path = os.path.join(folder, "x.%d" % child)
    try:
        with open(path, "rb") as f:
            new = pickle.load(f)
        os.unlink(path)
    except Exception:
        return
    for pattern, flags in new:
        if len(getattr(re, "_cache", ())) >= 400:     # `re` drops entries past 512
            break
        try:
            re.compile(pattern, flags)
        except Exception:
            pass
    KNOWN.update(getattr(re, "_cache", {}))
    if KEEP[0]:
        put(os.path.join(KEEP[0], "patterns"),
            pickle.dumps([(k[1], int(k[2])) for k in KNOWN if isinstance(k[1], (str, bytes))]))


def finish(status, folder, pid):
    patterns(folder)
    try:
        threading._shutdown()
    except Exception:
        pass
    try:
        atexit._run_exitfuncs()
    except Exception:
        pass
    for s in (sys.stdout, sys.stderr):
        try:
            s.flush()
        except Exception:
            status = status or 120
    # told from here, with every file closed: the server hears of the end only once the memory is given back, 0.6 ms
    # later. It finds the fifo gone then, which it takes as answered.
    os._exit(status & 255)


def work(folder, pid, plan, code, base_env, base_path):
    """In the fork: become the python3 the stand-in was asked to be. Returns (a reason) only to pass the call on."""
    isolated, unbuffered, no_bytecode, kind, value, rest = plan
    named = proc_args(pid)[2:]
    named = named[len(named) - len(rest) - 1] if kind == "file" else None     # the program as it was typed
    if kind == "file" and code is None:
        return "a program that is missing or does not compile"    # said in python3's own words
    env = proc_env(pid)
    if not isolated and any(v in env for v in START_VARS):
        return "a variable that changes how python3 starts"
    encoding = env.get("PYTHONIOENCODING") if not isolated else None
    if encoding and not re.fullmatch(r"cp1252|utf-8|ascii", encoding):
        return "an encoding this does not name as python3 does"
    relocate = any(env.get(v) != base_env.get(v) for v in LOCALE_VARS)
    if relocate and not sys.flags.utf8_mode:
        return "another locale"                       # only a server started in the C locale can stand in for it
    for name in ("o.%d" % pid, "e.%d" % pid):
        try:
            os.unlink(os.path.join(folder, name))
        except OSError:
            pass
    try:
        # the stand-in sent its pid with `echo $$ >req`: until that command is over, its standard output is the
        # request fifo (seen under load: 2 of 3,600 calls wrote their output into it)
        req = os.stat(os.path.join(folder, "req"))
        for _ in range(50000):
            out = os.stat("/proc/%d/fd/1" % pid)
            if (out.st_dev, out.st_ino) != (req.st_dev, req.st_ino):
                break
            time.sleep(0.0001)
        else:
            return "the stand-in's output is still the request fifo"
        fds = [open_stream(folder, pid, n) for n in (0, 1, 2)]
        os.chdir(os.readlink("/proc/%d/cwd" % pid))
    except OSError as e:
        return "streams: %s" % e
    for n, fd in enumerate(fds):
        os.dup2(fd, n)
        os.close(fd)
    for k in [k for k in os.environ if k not in env]:
        del os.environ[k]
    for k, v in env.items():
        if os.environ.get(k) != v:
            os.environ[k] = v
    if env.get("TZ") != base_env.get("TZ"):
        time.tzset()
    strict = False
    if relocate:
        # python3 started in a UTF-8 locale differs from one started in C (UTF-8 mode) by the locale it sets and
        # by standard input and output refusing bytes that are not UTF-8
        import locale
        try:
            now = locale.setlocale(locale.LC_CTYPE, "")
            utf8 = locale.nl_langinfo(locale.CODESET).upper().replace("-", "") == "UTF8"
        except locale.Error:
            now = "C"                                 # a locale this machine lacks: python3 stays in C, as this is
        if now.upper().replace("-", "") not in ("C", "POSIX", "C.UTF8"):
            if not utf8:
                return "a locale that is not UTF-8"
            strict = True
    streams(unbuffered, strict or bool(encoding), encoding)
    sys.path[:] = base_path
    sys.dont_write_bytecode = no_bytecode or (not isolated and bool(env.get("PYTHONDONTWRITEBYTECODE")))
    if not isolated:
        sys.pycache_prefix = env.get("PYTHONPYCACHEPREFIX") or None
        if sys.dont_write_bytecode:
            # the caller wants no __pycache__ in its tree: a module it imports is compiled once for the test file
            # and kept in the server's own folder, not compiled again by every call
            sys.pycache_prefix, sys.dont_write_bytecode = os.path.join(folder, "pycache"), False
        extra = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
        sys.path[0:0] = [os.path.dirname(os.path.realpath(value)) if kind == "file" else ""] + extra
        import site
        site.USER_SITE = site.USER_BASE = None
        user = site.getusersitepackages()
        if os.path.isdir(user):
            site.addsitedir(user)
    main = types.ModuleType("__main__")
    main.__dict__["__builtins__"] = __builtins__
    sys.modules["__main__"] = main
    status = 0
    try:
        if kind == "file":
            sys.argv = [named] + rest
            main.__file__ = value
            if code is None:
                code = compiled(value)                # no such file, or a syntax error: said as python3 says it
        else:
            sys.argv = ["-c" if kind == "code" else "-"] + rest
            text, name = (value, "<string>") if kind == "code" else (sys.stdin.read(), "<stdin>")
            if kind == "code" and sys.version_info >= (3, 13):    # from 3.13 on an error in a -c program shows its lines
                import linecache
                linecache.cache[name] = (len(text), None, text.splitlines(True), name)
            code = kept(text, name, KEEP[0] or folder)
        exec(code, main.__dict__)
    except SystemExit as e:
        if e.code is None:
            status = 0
        elif isinstance(e.code, int):
            status = e.code
        else:
            print(e.code, file=sys.stderr)
            status = 1
    except KeyboardInterrupt:
        status = 130
    except OSError as e:
        if kind == "file" and code is None:
            print("python3: can't open file %r: [Errno %d] %s" % (value, e.errno, e.strerror), file=sys.stderr)
            status = 2
        else:
            status = shown()
    except BaseException:
        status = shown()
    finish(status, folder, pid)


def shown():
    """Print the error as python3 does, without this file's own frames."""
    kind, value, tb = sys.exc_info()
    while tb is not None and tb.tb_frame.f_code.co_filename == __file__:
        tb = tb.tb_next
    traceback.print_exception(kind, value, tb)
    return 1


def start(folder, pid, base_env, base_path, close):
    """Fork the program for the stand-in <pid>; returns the fork's pid."""
    plan = code = None
    try:
        plan = parse(proc_args(pid)[2:])              # /bin/sh <stand-in> <python3's arguments...>
        if plan and plan[3] == "file":                # python3 knows its program by its whole path
            plan = plan[:4] + (os.path.join(os.readlink("/proc/%d/cwd" % pid), plan[4]),) + plan[5:]
            code = compiled(plan[4])
    except (OSError, SyntaxError, ValueError):
        pass
    child = os.fork()
    if child:
        return child
    signal.set_wakeup_fd(-1)
    signal.signal(signal.SIGCHLD, signal.SIG_DFL)
    signal.signal(signal.SIGTERM, signal.SIG_DFL)
    for fd in close:
        os.close(fd)
    why = "arguments this does not take"
    try:
        if plan is not None:
            why = work(folder, pid, plan, code, base_env, base_path)
    except BaseException:
        why = traceback.format_exc()
    try:
        with open(os.path.join(folder, "p.%d" % pid), "w") as f:
            f.write("%s\n" % why)
    finally:
        os._exit(PASS)


def answer(folder, pid, text):
    """True once the stand-in has the answer; False while it has not opened its fifo yet."""
    path = os.path.join(folder, "r.%d" % pid)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_NONBLOCK)
    except OSError as e:
        return e.errno != errno.ENXIO and not os.path.exists("/proc/%d" % pid) or e.errno == errno.ENOENT
    try:
        os.write(fd, (text + "\n").encode())
    except OSError:
        pass
    os.close(fd)
    try:
        os.unlink(path)
    except OSError:
        pass
    return True


def release(folder, running, waiting):
    """The test file is over: end the programs still running and the stand-ins still waiting. A stand-in waits on its
    fifo for an answer that no one would write, for ever, and bats waits for the stand-in (a CI run: killed at 900 s)."""
    for child in running:
        os.kill(child, signal.SIGKILL)                # a child not yet waited for: the pid is still its own
    for pid in list(running.values()) + [w[0] for w in waiting]:
        try:
            if any(a.startswith(folder) for a in proc_args(pid)[:2]):
                os.kill(pid, signal.SIGTERM)
        except OSError:
            pass


def main():
    folder = sys.argv[1]
    todo = list(PRELOAD)                              # read once here, there in every fork: one at a time below,
                                                      # while no call waits, so the first calls are taken at 40 ms
    if len(sys.argv) > 2:
        keep_open(sys.argv[2])
        todo += known_patterns()
    base_env, base_path = dict(os.environ), list(sys.path)
    KNOWN.update(getattr(re, "_cache", {}))
    wake_r, wake_w = os.pipe()
    os.set_blocking(wake_r, False)
    os.set_blocking(wake_w, False)
    signal.set_wakeup_fd(wake_w)
    signal.signal(signal.SIGCHLD, lambda *_: None)
    signal.signal(signal.SIGTERM, lambda *_: STOP.append(1))
    fifo = os.path.join(folder, "req")
    req = os.open(fifo, os.O_RDWR)
    with open(os.path.join(folder, "ready"), "w") as f:
        f.write(str(os.getpid()))
    running, waiting, buf = {}, [], b""
    while True:
        try:
            ready, _, _ = select.select([req, wake_r], [], [], 0 if todo else 0.001 if waiting else 0.2)
        except InterruptedError:
            ready = []
        if STOP:
            return release(folder, running, waiting)
        if todo and not ready:
            try:
                one = todo.pop(0)
                re.compile(*one) if isinstance(one, tuple) else __import__(one)
            except Exception:
                pass
            if not todo:
                KNOWN.update(getattr(re, "_cache", {}))
                gc.collect()
                gc.freeze()                           # what is loaded now is never walked, so never copied, in a fork
        if not ready and not waiting and not os.path.exists(fifo):
            return release(folder, running, waiting)  # the test file is over (pyhost_stop, or its folder removed)
        if wake_r in ready:
            try:
                os.read(wake_r, 4096)
            except OSError:
                pass
        if req in ready:
            buf += os.read(req, 4096)
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                if line == b"stop":
                    return release(folder, running, waiting)
                try:
                    pid = int(line)
                    os.mkfifo(os.path.join(folder, "r.%d" % pid), 0o600)
                except (ValueError, OSError):
                    continue
                running[start(folder, pid, base_env, base_path, (req, wake_r, wake_w))] = pid
        while running:
            try:
                child, st = os.waitpid(-1, os.WNOHANG)
            except ChildProcessError:
                break
            if not child:
                break
            pid = running.pop(child, None)
            if pid is None:
                continue
            learn(folder, child)
            passed = os.path.join(folder, "p.%d" % pid)
            if os.WIFSIGNALED(st):
                text = str(128 + os.WTERMSIG(st))
            elif os.WEXITSTATUS(st) == PASS and os.path.exists(passed):
                text = "F"
                if base_env.get("PYHOST_DEBUG"):
                    with open(passed) as f, open(os.path.join(folder, "passed-on"), "a") as log:
                        log.write(f.read())
                os.unlink(passed)
            else:
                text = str(os.WEXITSTATUS(st))
            waiting.append((pid, text, time.monotonic() + 30))
        waiting = [w for w in waiting if not answer(folder, w[0], w[1]) and time.monotonic() < w[2]]


if __name__ == "__main__":
    main()
