"""Still Life: play it.

    python3 play.py                 Life moves on a clock
    python3 play.py --mode land     Life moves one generation each time a piece lands
    python3 play.py --seed 42       the same pieces in the same order every time
    python3 play.py --rule MAZE     CONWAY, MAZE or CITIES

Keys
    left, right    move the piece
    space          turn it (fire on the cartridge)
    up             drop it
    down           fall faster
    P              pause
    R              the same game again
    N              a new game, new pieces
    M              switch between clock and land, and start again
    L              change the rule Life follows, and start again
    Q or Esc       quit

It needs only Python and the Tk that comes with it.
"""

import argparse
import glob
import os
import random
import sys
import time


def _find_tcl():
    """In a virtual environment made by uv, Tk looks for its own files in the
    wrong folder and will not start. Point it at the Python it came from."""
    for var, pattern, marker in (("TCL_LIBRARY", "tcl8*", "init.tcl"), ("TK_LIBRARY", "tk8*", "tk.tcl")):
        if var in os.environ:
            continue
        for folder in sorted(glob.glob(os.path.join(sys.base_prefix, "lib", pattern))):
            if os.path.exists(os.path.join(folder, marker)):
                os.environ[var] = folder
                break


_find_tcl()
import tkinter as tk  # noqa: E402  (after the folders are set)

from still_life_model import Game, FPS, MODES, RULE_NAMES
from still_life_screen import render, SW, SH, COLOUR_RGB

OFF = "#000000"


class App:
    def __init__(self, seed, mode, rule, scale, frames):
        self.seed, self.mode, self.rule, self.scale = seed, mode, rule, scale
        self.frames_left = frames          # for testing: quit after this many frames
        self.game = Game(seed, mode, rule)
        self.paused = False
        self.keys = set()
        self.last = None

        self.root = tk.Tk()
        self.root.configure(bg="black")
        self.small = tk.PhotoImage(width=SW, height=SH)
        self.big = self.small.zoom(scale)
        self.label = tk.Label(self.root, image=self.big, bd=0, bg="black")
        self.label.pack(padx=12, pady=12)
        self.root.bind("<KeyPress>", self.press)
        self.root.bind("<KeyRelease>", lambda e: self.keys.discard(e.keysym.lower()))
        self.root.focus_force()
        self.title()

        self.clock = time.monotonic()
        self.owed = 0.0
        self.tick()

    def title(self):
        self.root.title("Still Life   game %d   %s   %s" % (self.seed, self.mode, self.rule))

    def restart(self, seed=None, mode=None, rule=None):
        self.seed = self.seed if seed is None else seed
        self.mode = self.mode if mode is None else mode
        self.rule = self.rule if rule is None else rule
        self.game = Game(self.seed, self.mode, self.rule)
        self.paused = False
        self.title()

    def press(self, event):
        key = event.keysym.lower()
        self.keys.add(key)
        if key in ("q", "escape"):
            self.root.destroy()
        elif key == "p" and not self.game.over:
            self.paused = not self.paused
        elif key == "r":
            self.restart()
        elif key == "n":
            self.restart(seed=random.randrange(1, 1000))
        elif key == "m":
            self.restart(mode=MODES[1 - MODES.index(self.mode)])
        elif key == "l":
            self.restart(rule=RULE_NAMES[(RULE_NAMES.index(self.rule) + 1) % len(RULE_NAMES)])

    def draw(self):
        pic = render(self.game, self.paused)
        on = "#%02x%02x%02x" % COLOUR_RGB[self.game.colour()]
        if (pic, on) == self.last:
            return
        self.last = (pic, on)
        self.small.put(" ".join("{" + " ".join(on if bit else OFF for bit in row) + "}" for row in pic))
        self.big = self.small.zoom(self.scale)
        self.label.configure(image=self.big)

    def tick(self):
        now = time.monotonic()
        self.owed = min(self.owed + (now - self.clock) * FPS, 6)     # never more than 6 frames at once
        self.clock = now
        k = self.keys
        while self.owed >= 1:
            self.owed -= 1
            if not self.paused:
                self.game.frame(left="left" in k, right="right" in k, rotate="space" in k,
                                soft="down" in k,
                                hard="up" in k and "left" not in k and "right" not in k)
            if self.frames_left is not None:
                self.frames_left -= 1
                if self.frames_left <= 0:
                    self.root.destroy()
                    return
        self.draw()
        self.root.after(8, self.tick)


def main():
    ap = argparse.ArgumentParser(description="Still Life, the Python version.")
    ap.add_argument("--seed", type=int, default=random.randrange(1, 1000), help="game number, 1 to 999")
    ap.add_argument("--mode", choices=MODES, default="clock")
    ap.add_argument("--rule", choices=RULE_NAMES, default="CONWAY", type=str.upper)
    ap.add_argument("--scale", type=int, default=8, help="screen dots per picture dot")
    ap.add_argument("--frames", type=int, default=None, help=argparse.SUPPRESS)
    args = ap.parse_args()
    App(args.seed, args.mode, args.rule, args.scale, args.frames).root.mainloop()


if __name__ == "__main__":
    main()
