#!/usr/bin/env python3
"""قراءة أزرار لوحة المفاتيح عبر ويندوز/لينكس، مع تجاهل عجلة الفارة.
يرجّع: up, down, left, right, enter, back, quit, home, end, حرف واحد، أو None"""
import os
import sys


class Keyboard:
    """يدخل وضع raw مؤقتًا على لينكس، ويرجّعه عند الخروج"""

    def __enter__(self):
        self._old = None
        if os.name != "nt":
            import termios
            import tty
            self._fd = sys.stdin.fileno()
            self._old = termios.tcgetattr(self._fd)
            tty.setcbreak(self._fd)
        return self

    def __exit__(self, *a):
        if self._old is not None:
            import termios
            termios.tcsetattr(self._fd, termios.TCSADRAIN, self._old)

    # ── ويندوز ───────────────────────────────────────────
    def _read_win(self, timeout):
        import msvcrt
        import time
        end = time.monotonic() + timeout
        while not msvcrt.kbhit():
            if time.monotonic() >= end:
                return None
            time.sleep(0.01)
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):             # مفتاح خاص (سهم/وظيفي)
            code = msvcrt.getwch()
            return {"H": "up", "P": "down", "K": "left", "M": "right",
                    "G": "home", "O": "end"}.get(code)
        return self._decode(ch)

    # ── لينكس ────────────────────────────────────────────
    def _read_nix(self, timeout):
        import select
        if not select.select([sys.stdin], [], [], timeout)[0]:
            return None
        ch = os.read(sys.stdin.fileno(), 1).decode(errors="ignore")
        if ch == "\x1b":                       # بداية تسلسل
            seq = ""
            while select.select([sys.stdin], [], [], 0.002)[0]:
                seq += os.read(sys.stdin.fileno(), 1).decode(errors="ignore")
            return self._decode_seq(seq)
        return self._decode(ch)

    def _decode_seq(self, seq):
        if seq.startswith("[M") or seq.startswith("[<"):   # عجلة/زر فارة: تجاهل
            return None
        tail = seq[-1:]
        arrows = {"A": "up", "B": "down", "C": "right", "D": "left",
                  "H": "home", "F": "end"}
        if seq[:1] == "[" and tail in arrows:
            return arrows[tail]
        if seq in ("[1~", "[H"):
            return "home"
        if seq in ("[4~", "[F"):
            return "end"
        return None

    def _decode(self, ch):
        if ch in ("\r", "\n"):
            return "enter"
        if ch in ("\x7f", "\b"):
            return "back"
        if ch == "\x03":                       # Ctrl+C
            return "quit"
        if ch == "\x1b":
            return "quit"
        if ch in ("j", "J"):
            return "down"
        if ch in ("k", "K"):
            return "up"
        if ch in ("q", "Q"):
            return "quit"
        return ch

    def get(self, timeout=0.5):
        return self._read_win(timeout) if os.name == "nt" else self._read_nix(timeout)
