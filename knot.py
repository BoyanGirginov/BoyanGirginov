"""A trefoil woven from one strand per Berkshire / S&P 500 reporting period.

Run python knot.py for the terminal version, or python knot.py --svg to
rebuild the GitHub banner. Both versions use the standard library only.
"""

import argparse
from math import cos, sin, hypot, pi, tau
from pathlib import Path
import random
import shutil
import sys
import time

from charts import read_returns


HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1080, 360
INK = "#040e10"
GREEN, CYAN = "#58ffad", "#42d3ff"


def center(t):
    """Parametric trefoil. Each third has one overpass and one underpass."""
    return sin(t) + 2*sin(2*t), cos(t) - 2*cos(2*t), sin(3*t)


def project(t, angle, spin=0, r=0.51):
    """Wrap a filament around the centerline and rotate it in three dimensions."""
    x, y, z = center(t)
    dx, dy, dz = cos(t) + 4*cos(2*t), -sin(t) + 4*sin(2*t), 3*cos(3*t)
    run = hypot(dx, dy)
    speed = hypot(run, dz)
    a = angle + 2*t
    nx, ny = -dy/run, dx/run
    x += r * (nx*cos(a) - dx/run * dz/speed * sin(a))
    y += r * (ny*cos(a) - dy/run * dz/speed * sin(a))
    z += r * run/speed * sin(a)
    x, z = x*cos(spin) + z*sin(spin), z*cos(spin) - x*sin(spin)
    roll = 0.33
    return x*cos(roll) - y*sin(roll), y*cos(roll) + x*sin(roll), z


def strands(periods):
    peak = max(abs(float(p.gap)) for p in periods) or 1
    for i, row in enumerate(periods):
        # A power scale keeps small differences visible next to 1976.
        color = GREEN if row.gap > 0 else CYAN
        intensity = (abs(float(row.gap)) / peak) ** .38
        yield row.year, tau*i/len(periods), color, intensity


def path(points):
    return "M" + " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def screen(x, y, z):
    return 845 + 47*x, 189 + 47*y


def weave(periods):
    # Draw the far three arcs first. Each foreground pass shadows the strands below it.
    arcs = []
    paths = []
    for side in (1, 0):
        for i in range(side, 6, 2):
            steps = [pi*(i+j/60)/3 for j in range(61)]
            if side == 0:
                spine = path(screen(*project(t, 0, r=0)) for t in steps[6:42])
                for width, opacity in [(73, .13), (60, .4), (48, .98)]:
                    arcs.append(f'<path d="{spine}" stroke-linecap="butt" stroke="{INK}" stroke-width="{width}" opacity="{opacity}"/>')
            for year, angle, color, light in strands(periods):
                curve = path(screen(*project(t, angle)) for t in steps)
                alpha = (.24 + .68*light) * (.73 if side else 1)
                paths.append(f'<path id="y{year}-{i}" pathLength="100" d="{curve}"/>')
                arcs.append(f'<use xlink:href="#y{year}-{i}" stroke="{color}" '
                            f'stroke-width=".92" opacity="{alpha:.2f}"/>')
            # Six arcs of length 100 share one traveling highlight per selected strand.
            for period in periods[::5]:
                year = period.year
                phase = (year*0.61 - i) % 6
                arcs.append(f'<use class="trace" xlink:href="#y{year}-{i}" '
                            f'style="animation-delay:-{phase*2:.2f}s"/>')
    return "\n".join(["<defs>", *paths, "</defs>", *arcs])


def rain(periods):
    """Make the terminal texture from the digits in the input file."""
    rng = random.Random(1965)
    items = []
    for i, p in enumerate(periods):
        x = 20 + i*17.4
        strength = .16 if x < 560 else .55
        digits = f"{p.year}{p.berkshire:+}{p.index:+}".replace(".", "")
        start = rng.randint(-7, 23)
        items.append(f'<g class="fall" style="animation-delay:-{rng.uniform(0,8):.1f}s;'
                     f'animation-duration:{rng.uniform(6,14):.1f}s">')
        for j, char in enumerate(digits):
            y = (start+j)*14
            if -20 < y < HEIGHT+20:
                opacity = strength * ((j+1)/len(digits))**1.8
                items.append(f'<text x="{x:.0f}" y="{y}" opacity="{opacity:.2f}">{char}</text>')
        items.append('</g>')
    return '\n'.join(items)


def banner(periods):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">
<title>Boyan Girginov — Financial data visualization</title>
<desc>Each strand represents a reporting period from 1965 through 2025. Mint means Berkshire led, cyan means the S&amp;P 500 led. Larger differences shine brighter.</desc>
<defs>
  <radialGradient id="light" cx="840" cy="170" r="323" gradientUnits="userSpaceOnUse">
    <stop stop-color="#08312c"/><stop offset="1" stop-color="{INK}"/>
  </radialGradient>
  <linearGradient id="shade"><stop stop-color="{INK}" stop-opacity=".55"/><stop offset=".76" stop-color="{INK}" stop-opacity="0"/></linearGradient>
  <clipPath id="frame"><rect width="1080" height="360" rx="18"/></clipPath>
</defs>
<style>
  .mono {{font-family:"Cascadia Mono",Consolas,"Liberation Mono",monospace}}
  .sans {{font-family:"Inter","Segoe UI",Helvetica,Arial,sans-serif}}
  @keyframes stream {{0% {{transform:translateY(-46px);opacity:0}} 25%,75% {{opacity:1}} 100% {{transform:translateY(46px);opacity:0}}}}
  .trace {{display:none}}
  @keyframes travel {{to {{stroke-dashoffset:-600}}}}
  @keyframes blink {{0%,54% {{opacity:1}} 55%,100% {{opacity:0}}}}
  @media (max-width:560px) {{
    .prompt {{transform:translate(-23px,-48px) scale(1.43)}}
    .role {{font-size:39px}}
  }}
  @media (prefers-reduced-motion:no-preference) {{
    .fall {{animation:stream 8s linear infinite}}
    .trace {{display:inline; stroke:#e9fff7; stroke-width:1.75; stroke-dasharray:6 594; animation:travel 12s linear infinite}}
    .cursor {{animation:blink 1.4s steps(1) infinite}}
  }}
</style>
<g clip-path="url(#frame)">
<rect width="1080" height="360" fill="{INK}"/>
<rect width="1080" height="360" fill="url(#light)"/>
<g class="mono" font-size="13" fill="{GREEN}">{rain(periods)}</g>
<rect width="1080" height="360" fill="url(#shade)"/>
<g fill="none" stroke-linecap="round" stroke-linejoin="round">
{weave(periods)}
</g>
<g class="mono prompt" font-size="22" fill="#c7e9dc">
<text x="54" y="106"><tspan fill="{GREEN}">bobby@sofia</tspan><tspan fill="#8aafa6">:~$ </tspan>whoami</text>
<rect class="cursor" x="337" y="89" width="12" height="21" fill="{GREEN}"/>
</g>
<text class="sans" x="49" y="202" fill="#edfff8" font-size="76" font-weight="700" letter-spacing="-2.7">Boyan Girginov</text>
<text class="sans role" x="54" y="264" fill="#aaccc3" font-size="30" font-weight="400" letter-spacing="-.5">Financial data visualization</text>
</g>
</svg>
"""


def frame(periods, selected, columns, lines, spin=0, color=False):
    """Project the same strands onto character cells with a small depth buffer."""
    width, height = max(1, columns-1), max(1, lines-3)
    scale = min(width/14, height/7)
    samples = max(120, int(scale * 58))
    grid = [[(-10, "", " ")] * width for _ in range(height)]
    for year, angle, hue, light in strands(periods):
        active = year == selected.year
        shade = 97 if active else (92 if hue == GREEN else 96)
        ink = f"\033[{shade}m" if color else ""
        for i in range(samples):
            x, y, z = project(tau*i/samples, angle, spin)
            u = int(width/2 + scale*x*2)
            v = int(height/2 + scale*y)
            if 0 <= u < width and 0 <= v < height and z > grid[v][u][0]:
                tone = min(7, max(0, int(2.4 + z*1.9 + light*2.7)))
                grid[v][u] = (z, ink, "#" if active else ".,:;=+*%"[tone])
    image = []
    for line in grid:
        previous = ""
        text = []
        for _, ink, glyph in line:
            if ink and ink != previous:
                text.append(ink)
                previous = ink
            text.append(glyph)
        image.append("".join(text) + ("\033[0m" if color else ""))
    label = (f"{selected.year}   BRK {selected.berkshire:+}%   S&P 500 {selected.index:+}%"
             f"   gap {selected.gap:+} pp")
    return "\n".join(image + [label[:width].center(width)])


def play(periods, year=None, still=False):
    animated = not still and sys.stdout.isatty()
    start = time.monotonic()
    try:
        if animated:
            print("\033[?1049h\033[?25l", end="")
        while True:
            elapsed = time.monotonic() - start
            index = int(elapsed / 1.5) % len(periods) if animated else 0
            selected = periods[index] if year is None else next(p for p in periods if p.year == year)
            columns, lines = shutil.get_terminal_size((80, 26))
            art = frame(periods, selected, min(columns, 160), min(lines, 56),
                        spin=elapsed*.45 if animated else 0, color=animated)
            if not animated:
                print(art)
                return
            print("\033[H" + art + "\033[J", end="", flush=True)
            time.sleep(.045)
    except KeyboardInterrupt:
        pass
    finally:
        if animated:
            print("\033[0m\033[?25h\033[?1049l", end="", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, help="Keep one reporting period highlighted")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--still", action="store_true", help="Print one frame without color")
    mode.add_argument("--svg", action="store_true", help="Regenerate knot.svg")
    args = parser.parse_args()
    periods = read_returns()
    if args.year is not None and (args.svg or args.year not in {p.year for p in periods}):
        parser.error("--year selects a terminal strand from 1965 through 2025")
    if args.svg:
        (HERE / "knot.svg").write_bytes(banner(periods).encode("utf-8"))
    else:
        play(periods, args.year, args.still)
