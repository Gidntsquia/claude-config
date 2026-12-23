"""A headless Firefox of this tool's own: its own instance, on a scratch profile and a free port, kept or not for later runs.

A Firefox kept for the next run with the same folder has its profile in that folder and is described in firefox.json there;
one run at a time holds the file lock. A kept one that is gone, silent, differently set up or refuses a session is killed and
a new one started."""

import contextlib
import fcntl
import json
import os
import shutil
import signal
import socket
import subprocess
import tempfile
import time

from bidi import Bidi, Fail

PROFILE_PREFIX = "phone-ff-"
PREFERENCES = {
    "browser.shell.checkDefaultBrowser": "false",
    "app.update.auto": "false",
    "app.update.enabled": "false",
    "datareporting.policy.dataSubmissionEnabled": "false",
    "toolkit.telemetry.reportingpolicy.firstRun": "false",
    "browser.aboutwelcome.enabled": "false",
    "remote.active-protocols": "1",
}

# A Firefox that starts while an update waits installs it, under the user's open Firefox too, and exits with code 0
ENVIRONMENT = {**os.environ, "MOZ_DISABLE_UPDATE_PROCESSING": "1"}


def free_port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


def is_alive(group):
    with contextlib.suppress(OSError):  # a Firefox of an earlier run is no child of this one
        os.waitpid(group, os.WNOHANG)
    try:
        os.killpg(group, 0)
    except OSError:
        return False
    return True


def end_group(group):
    """ends a Firefox by the process group this tool started it in"""
    for signal_number in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(group, signal_number)
        except OSError:
            return
        deadline = time.time() + 3
        while time.time() < deadline:
            if not is_alive(group):
                return
            time.sleep(0.02)


class KeptFirefox:
    """the folder that holds a Firefox from one run to the next"""

    def __init__(self, folder):
        self.record_path = os.path.join(folder, "firefox.json")
        os.makedirs(folder, exist_ok=True)
        self.lock = open(os.path.join(folder, "lock"), "w", encoding="utf-8")  # noqa: SIM115 (held for the whole run)
        fcntl.flock(self.lock, fcntl.LOCK_EX)

    def read(self):
        """{pid, port, prof, app, overlay}, or None when there is none or the file is not whole"""
        try:
            with open(self.record_path, encoding="utf-8") as file:
                record = json.load(file)
        except (OSError, ValueError):
            return None
        kinds = {"pid": int, "port": int, "prof": str}
        whole = isinstance(record, dict) and all(isinstance(record.get(key), kind) for key, kind in kinds.items())
        return record if whole else None

    def write(self, record):
        with open(self.record_path, "w", encoding="utf-8") as file:
            json.dump(record, file)

    def end(self, record):
        """kills the Firefox and forgets it; only a profile this tool made is removed"""
        if record:
            end_group(record["pid"])
            if os.path.basename(record["prof"]).startswith(PROFILE_PREFIX):
                shutil.rmtree(record["prof"], ignore_errors=True)
        with contextlib.suppress(FileNotFoundError):
            os.remove(self.record_path)

    def release(self):
        self.lock.close()


class HeadlessFirefox:
    """`with HeadlessFirefox(app, keep_folder) as firefox`: firefox.bidi is an open session"""

    def __init__(self, app, keep_folder=None):
        self.app = app
        self.keep_folder = keep_folder
        self.overlay = os.environ.get("PHONE_OVERLAY_SCROLLBARS") or "1"
        self.port_wait = float(os.environ.get("PHONE_PORT_WAIT") or 20)
        self.kept = self.bidi = self.tab = self.record = None

    def __enter__(self):
        try:
            self._open()
        except BaseException:
            self.close()
            raise
        return self

    def __exit__(self, *_):
        self.close()

    def _open(self):
        if self.keep_folder:
            self.kept = KeptFirefox(self.keep_folder)
            if self._use_kept():
                return
        self._start()
        if self.kept:
            self.kept.write(self.record)

    def _use_kept(self):
        record = self.kept.read()
        if record and record.get("app") == self.app and record.get("overlay") == self.overlay:
            try:
                os.kill(record["pid"], 0)
                self.bidi = Bidi(record["port"])
                self.bidi.open_session()
            except (Fail, OSError):
                self.bidi = None
            else:
                self.record = record
                return True
        self.kept.end(record)
        return False

    def _start(self):
        profile = tempfile.mkdtemp(prefix=PROFILE_PREFIX, dir=self.keep_folder)
        with open(os.path.join(profile, "user.js"), "w", encoding="utf-8") as file:
            for name, value in {**PREFERENCES, "ui.useOverlayScrollbars": self.overlay}.items():
                file.write(f'user_pref("{name}", {value});\n')
        port = free_port()
        # its own process group, so that its child processes end with it
        process = subprocess.Popen(
            [
                os.path.join(self.app, "Contents", "MacOS", "firefox"),
                *("--headless", f"--remote-debugging-port={port}", "-new-instance", "-profile", profile),
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=ENVIRONMENT,
            start_new_session=True,
        )
        self.record = {"pid": process.pid, "port": port, "prof": profile, "app": self.app, "overlay": self.overlay}
        self.bidi = self._connect(process, port)
        self.bidi.open_session()

    def _connect(self, process, port):
        last_reason, deadline = "nothing listens", time.time() + self.port_wait
        while time.time() < deadline:
            if process.poll() is not None:
                raise Fail(f"Firefox exited with code {process.returncode} before its port {port} answered")
            try:
                return Bidi(port)
            except Fail as why:
                last_reason = str(why)
            except OSError as error:
                last_reason = error.strerror or str(error)
            time.sleep(0.04)
        raise Fail(f"port {port} did not answer in {self.port_wait:g} s ({last_reason})")

    def open_tab(self):
        """a tab of its own: the first context of getTree refuses setViewport"""
        self.tab = self.bidi.command("browsingContext.create", type="tab")["context"]

    def _is_left_running(self):
        """with a folder to keep it in: closes the tab and the session only; False when Firefox does not answer"""
        if not (self.kept and self.bidi and self.kept.read()):
            return False
        try:
            self.bidi.end_session(self.tab)
        except (Fail, OSError):
            return False
        finally:
            self.bidi.connection.close()
        return True

    def close(self):
        if self.kept:
            if not self._is_left_running():
                self.kept.end(self.record)
            self.kept.release()
        elif self.record:
            end_group(self.record["pid"])
            shutil.rmtree(self.record["prof"], ignore_errors=True)
