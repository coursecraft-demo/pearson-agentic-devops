import os, select, sys, termios, time, tty

def fmt(s):
    m, s = divmod(s, 60)
    return f"{int(m):02d}:{s:04.1f}"

def draw(lines):
    sys.stdout.write("\033[H\033[J" + "\n".join(lines) + "\n")
    sys.stdout.flush()

fd = sys.stdin.fileno()
old = termios.tcgetattr(fd)
laps = []
try:
    tty.setcbreak(fd)
    draw(["Stopwatch", "", "Press Return to start."])
    while sys.stdin.read(1) not in ("\r", "\n"):
        pass
    start = time.monotonic()
    lap_start = start
    stopped = None
    while stopped is None:
        now = time.monotonic()
        lines = ["Stopwatch", "", f"Total  {fmt(now - start)}", f"Lap {len(laps) + 1}  {fmt(now - lap_start)}", ""]
        lines += [f"Lap {i + 1}: {fmt(v)}" for i, v in enumerate(laps)]
        lines += ["", "Return: lap    S: stop"]
        draw(lines)
        if select.select([sys.stdin], [], [], 0.1)[0]:
            ch = sys.stdin.read(1)
            now = time.monotonic()
            if ch in ("\r", "\n"):
                laps.append(now - lap_start)
                lap_start = now
            elif ch in ("s", "S"):
                laps.append(now - lap_start)
                stopped = now - start
    lines = ["Stopwatch", ""] + [f"Lap {i + 1}: {fmt(v)}" for i, v in enumerate(laps)]
    lines += [f"Total: {fmt(stopped)}", "", "Saved to ~/stopwatch-times.txt"]
    with open(os.path.expanduser("~/stopwatch-times.txt"), "w") as f:
        f.write("\n".join([f"Lap {i + 1}: {fmt(v)}" for i, v in enumerate(laps)] + [f"Total: {fmt(stopped)}"]) + "\n")
    draw(lines)
finally:
    termios.tcsetattr(fd, termios.TCSADRAIN, old)
