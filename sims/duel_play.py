"""Still Life for two: play the duel. Two players on one keyboard, or one
against the computer.

    python3 duel_play.py                 two players
    python3 duel_play.py --cpu           the right-hand well is the computer
    python3 duel_play.py --cpu --pace 4  a quicker computer (default 7; larger is slower)
    python3 duel_play.py --glider 25     points to fill the meter (default 40)
    python3 duel_play.py --rule MAZE     CONWAY, MAZE or CITIES

Keys
                 left player     right player
    move         A, D            left, right
    turn         F or G          Return or /
    drop         W               up
    fall faster  S               down

    P pause, R the same duel again, N a new duel, Q or Esc quit

Points fill the meter under your well. Each time it fills, a glider lands at
the top of your rival's well, and every third time the R-pentomino is their
next piece instead. The first well with a live cell in the top row loses.
"""
import argparse
import random
import time

import play                                     # sets up Tk on this Mac, as play.py does
from duel_model import Duel, Careful, GLIDER_POINTS
from duel_screen import render, SW, SH
from still_life_model import FPS, RULE_NAMES
from still_life_screen import COLOUR_RGB

tk = play.tk
OFF = "#000000"
KEYS = ({"left": {"a"}, "right": {"d"}, "rotate": {"f", "g"}, "hard": {"w"}, "soft": {"s"}},
        {"left": {"left"}, "right": {"right"}, "rotate": {"return", "slash"}, "hard": {"up"}, "soft": {"down"}})


class App:
    def __init__(self, seed, rule, glider, cpu, pace, scale, frames):
        self.seed, self.rule, self.glider, self.cpu, self.pace, self.scale = seed, rule, glider, cpu, pace, scale
        self.frames_left = frames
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
        self.restart()
        self.clock = time.monotonic()
        self.owed = 0.0
        self.tick()

    def restart(self, seed=None):
        self.seed = self.seed if seed is None else seed
        self.duel = Duel(self.seed, self.rule, glider_points=self.glider)
        self.computer = Careful(self.pace) if self.cpu else None
        self.paused = False
        who = "you against the computer" if self.cpu else "two players"
        self.root.title(f"Still Life duel   game {self.seed}   {self.rule}   {who}")

    def press(self, event):
        key = event.keysym.lower()
        self.keys.add(key)
        if key in ("q", "escape"):
            self.root.destroy()
        elif key == "p" and not self.duel.over:
            self.paused = not self.paused
        elif key == "r":
            self.restart()
        elif key == "n":
            self.restart(random.randrange(1, 1000))

    def stick(self, side):
        k = KEYS[side]
        out = {name: bool(self.keys & keys) for name, keys in k.items()}
        out["hard"] = out["hard"] and not (out["left"] or out["right"])
        return out

    def draw(self):
        pic = render(self.duel, self.paused)
        on = "#%02x%02x%02x" % COLOUR_RGB[self.duel.colour()]
        if (pic, on) == self.last:
            return
        self.last = (pic, on)
        self.small.put(" ".join("{" + " ".join(on if bit else OFF for bit in row) + "}" for row in pic))
        self.big = self.small.zoom(self.scale)
        self.label.configure(image=self.big)

    def tick(self):
        now = time.monotonic()
        self.owed = min(self.owed + (now - self.clock) * FPS, 6)
        self.clock = now
        while self.owed >= 1:
            self.owed -= 1
            if not self.paused:
                right = self.computer.push(self.duel.games[1]) if self.computer else self.stick(1)
                self.duel.frame(self.stick(0), right)
            if self.frames_left is not None:
                self.frames_left -= 1
                if self.frames_left <= 0:
                    self.root.destroy()
                    return
        self.draw()
        self.root.after(8, self.tick)


def main():
    ap = argparse.ArgumentParser(description="Still Life for two, the Python version.")
    ap.add_argument("--seed", type=int, default=random.randrange(1, 1000), help="game number, 1 to 999")
    ap.add_argument("--rule", choices=RULE_NAMES, default="CONWAY", type=str.upper)
    ap.add_argument("--glider", type=int, default=GLIDER_POINTS, help="points that fill the meter")
    ap.add_argument("--cpu", action="store_true", help="the right-hand well is the computer")
    ap.add_argument("--pace", type=int, default=7, help="frames between the computer's presses")
    ap.add_argument("--scale", type=int, default=8, help="screen dots per picture dot")
    ap.add_argument("--frames", type=int, default=None, help=argparse.SUPPRESS)
    a = ap.parse_args()
    App(a.seed, a.rule, a.glider, a.cpu, a.pace, a.scale, a.frames).root.mainloop()


if __name__ == "__main__":
    main()
