"""Talking WebDriver BiDi to a Firefox on this machine, with nothing but Python's own library."""

import base64
import json
import os
import socket
import struct

TEXT, CLOSE, PING, PONG = 1, 8, 9, 10  # the kinds of websocket frame


class Fail(Exception):
    """why there is no picture, in words for the user"""


class WebSocket:
    """The little of RFC 6455 that BiDi needs: text messages out (masked) and in (any size, in fragments, with pings)."""

    def __init__(self, port, path, timeout):
        self.socket = socket.create_connection(("127.0.0.1", port), timeout=timeout)
        self.received = bytearray()
        key = base64.b64encode(os.urandom(16)).decode()
        self.socket.sendall(
            (
                f"GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
            ).encode()
        )
        while b"\r\n\r\n" not in self.received:
            self._receive(" during the handshake")
        head, _, rest = bytes(self.received).partition(b"\r\n\r\n")
        self.received = bytearray(rest)
        status = head.split(b"\r\n")[0].decode(errors="replace")
        if " 101" not in status:
            raise Fail(f'the port answered "{status}", not a websocket')

    def _receive(self, when=""):
        data = self.socket.recv(1 << 20)
        if not data:
            raise Fail(f"Firefox closed the connection{when}")
        self.received += data

    def _read(self, count):
        while len(self.received) < count:
            self._receive()
        data = bytes(self.received[:count])
        del self.received[:count]
        return data

    def _send_frame(self, kind, data):
        length, mask = len(data), os.urandom(4)
        if length < 126:
            head = struct.pack("!BB", 0x80 | kind, 0x80 | length)
        elif length < 65536:
            head = struct.pack("!BBH", 0x80 | kind, 0x80 | 126, length)
        else:
            head = struct.pack("!BBQ", 0x80 | kind, 0x80 | 127, length)
        self.socket.sendall(head + mask + masked(data, mask))

    def _read_frame(self):
        """(is it the last of its message, its kind, its data)"""
        first, second = self._read(2)
        length = second & 0x7F
        if length == 126:
            length = struct.unpack("!H", self._read(2))[0]
        elif length == 127:
            length = struct.unpack("!Q", self._read(8))[0]
        mask = self._read(4) if second & 0x80 else None
        data = self._read(length)
        return bool(first & 0x80), first & 0x0F, masked(data, mask) if mask else data

    def send(self, text):
        self._send_frame(TEXT, text.encode())

    def receive(self):
        message = bytearray()
        while True:
            is_last, kind, data = self._read_frame()
            if kind == CLOSE:
                raise Fail("Firefox closed the connection")
            if kind == PING:
                self._send_frame(PONG, data)
            elif kind != PONG:
                message += data
                if is_last:
                    return message.decode("utf-8", errors="replace")

    def close(self):
        self.socket.close()


def masked(data, mask):
    return bytes(byte ^ mask[i & 3] for i, byte in enumerate(data))


class Bidi:
    """one BiDi session"""

    def __init__(self, port):
        self.connection = WebSocket(port, "/session", timeout=60)
        self.last_id = 0

    def command(self, method, **params):
        self.last_id += 1
        self.connection.send(json.dumps({"id": self.last_id, "method": method, "params": params}))
        while True:
            try:
                answer = json.loads(self.connection.receive())
            except socket.timeout:
                waited = int(self.connection.socket.gettimeout())
                raise Fail(f"BiDi {method}: no answer in {waited} s") from None
            if answer.get("id") != self.last_id:  # an event
                continue
            if answer.get("type") == "error":
                why = ((answer.get("message") or "").splitlines() or [""])[0]
                raise Fail(f"BiDi {method}: {answer.get('error')}: {why[:200]}")
            return answer.get("result") or {}

    def open_session(self):
        self.command("session.new", capabilities={})

    def end_session(self, tab):
        """closes the tab and the session; the browser stays"""
        self.connection.socket.settimeout(10)
        if tab:
            self.command("browsingContext.close", context=tab)
        self.command("session.end")
