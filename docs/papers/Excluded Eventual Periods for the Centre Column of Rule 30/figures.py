"""Emit the manuscript's figures as TikZ, every cell computed from Rule 30.

Run ``python figures.py --check`` to assert the property each figure claims
without writing files; without ``--check`` the fragments are written to
``figures/`` beside this script.  Standard library only.
"""

from __future__ import annotations

import argparse
import random
from pathlib import Path

from validate_excluded_periods import residual_single_run_words

CELL = 0.058
INK = "ruleink"
BAND = "ruleband"
MARK = "rulegold"
PAD = 1.6


def f(a: int, b: int, c: int) -> int:
    return a ^ (b | c)


def lone_seed(steps: int) -> list[dict[int, int]]:
    rows = [{0: 1}]
    for _ in range(steps):
        prev = rows[-1]
        lo, hi = min(prev) - 1, max(prev) + 1
        rows.append({i: f(prev.get(i - 1, 0), prev.get(i, 0), prev.get(i + 1, 0))
                     for i in range(lo, hi + 1)})
    return rows


def driven(row: list[int], drive: list[int]) -> list[list[int]]:
    """Rows of RHP(row, drive); index 0 holds the drive bit, cells 1.. follow.

    The row is finite but every displayed cell must lie inside its dependency
    cone; callers pass a row at least ``len(drive)`` cells longer than shown.
    """
    cur = [drive[0]] + list(row)
    rows = [cur]
    for t in range(1, len(drive)):
        nxt = [drive[t]]
        for i in range(1, len(cur) - 1):
            nxt.append(f(cur[i - 1], cur[i], cur[i + 1]))
        cur = nxt
        rows.append(cur)
    return rows


# --- drawing primitives, shared look with the companion note -------------

def _y(t: float) -> float:
    return -t * CELL


def card(x0: int, x1: int, steps: int, stroke: bool) -> str:
    pad = PAD * CELL
    style = "rulecardline" if stroke else "rulecardfill"
    op = "draw" if stroke else "fill"
    return (f"  \\{op}[{style}] ({x0 * CELL - pad:.4f},{pad:.4f}) rectangle "
            f"({x1 * CELL + pad:.4f},{_y(steps + 1) - pad:.4f});")


def band(x: int, steps: int, color: str = BAND) -> list[str]:
    pad = PAD * CELL
    top, bot = pad, _y(steps + 1) - pad
    return [f"  \\fill[{color}] ({x * CELL:.4f},{top:.4f}) rectangle "
            f"({(x + 1) * CELL:.4f},{bot:.4f});"]


def band_edges(x: int, steps: int) -> list[str]:
    pad = PAD * CELL
    top, bot = pad, _y(steps + 1) - pad
    return [f"  \\draw[{MARK}!65, line width=0.3pt] ({e * CELL:.4f},{top:.4f}) -- "
            f"({e * CELL:.4f},{bot:.4f});" for e in (x, x + 1)]


def tint(x0: int, x1: int, t0: int, t1: int, color: str) -> str:
    return (f"  \\fill[{color}] ({x0 * CELL:.4f},{_y(t0):.4f}) rectangle "
            f"({(x1 + 1) * CELL:.4f},{_y(t1 + 1):.4f});")


def cell(x: int, t: int, color: str = INK) -> str:
    return (f"  \\fill[{color}] ({x * CELL:.4f},{_y(t):.4f}) "
            f"rectangle ++({CELL:.4f},{-CELL:.4f});")


def ring(x: int, t: int, color: str = MARK) -> list[str]:
    cx, cy, r = (x + 0.5) * CELL, _y(t + 0.5), CELL * 0.95
    return [f"  \\draw[white, line width=1.2pt] ({cx:.4f},{cy:.4f}) circle ({r:.4f});",
            f"  \\draw[{color}, line width=0.6pt] ({cx:.4f},{cy:.4f}) circle ({r:.4f});"]


def outline(x0: int, x1: int, t: int, color: str = MARK) -> list[str]:
    """A rounded frame around cells x0..x1 at time t."""
    e = CELL * 0.18
    box = (f"({x0 * CELL - e:.4f},{_y(t) + e:.4f}) rectangle "
           f"({(x1 + 1) * CELL + e:.4f},{_y(t + 1) - e:.4f})")
    return [f"  \\draw[white, line width=1.6pt, rounded corners=0.8pt] {box};",
            f"  \\draw[{color}!85!black, line width=0.85pt, rounded corners=0.8pt] {box};"]


def caret(x: int, steps: int) -> str:
    pad = PAD * CELL
    y1 = _y(steps + 1) - pad
    cx, half = (x + 0.5) * CELL, CELL * 0.95
    return (f"  \\fill[{MARK}] ({cx - half:.4f},{y1:.4f}) -- ({cx + half:.4f},{y1:.4f}) "
            f"-- ({cx:.4f},{y1 + CELL * 0.75:.4f}) -- cycle;")


def tick(x: int, t: int, text: str, side: str = "left") -> str:
    pad = PAD * CELL
    if side == "left":
        return (f"  \\node[anchor=east, font=\\tiny, text=ruleblue!80!black, inner sep=1pt] "
                f"at ({x * CELL - pad:.4f},{_y(t + 0.5):.4f}) {{{text}}};")
    return (f"  \\node[anchor=west, font=\\tiny, text=ruleblue!80!black, inner sep=1pt] "
            f"at ({x * CELL + pad:.4f},{_y(t + 0.5):.4f}) {{{text}}};")


# --- Figure 1: the split at the center column ----------------------------

SPLIT_STEPS = 22
SPLIT_HALF = 23


def pin_time(rows: list[dict[int, int]]) -> int:
    """A time with c_t = 0 and x_1(t) = 1, where the mask Z_t is live."""
    for t in range(12, SPLIT_STEPS):
        if rows[t].get(0, 0) == 0 and rows[t].get(1, 0) == 1:
            return t
    raise AssertionError("no live mask time in range")


def split_figure() -> str:
    rows = lone_seed(SPLIT_STEPS + 1)
    t0 = pin_time(rows)
    out = [card(-SPLIT_HALF, SPLIT_HALF + 1, SPLIT_STEPS, stroke=False)]
    out.append(tint(-SPLIT_HALF, -1, 0, SPLIT_STEPS, "ruleblue!9"))
    out.append(tint(1, SPLIT_HALF, 0, SPLIT_STEPS, "rulegold!9"))
    out.extend(band(0, SPLIT_STEPS))
    for t in range(SPLIT_STEPS + 1):
        for x, v in rows[t].items():
            if v and -SPLIT_HALF <= x <= SPLIT_HALF:
                out.append(cell(x, t))
    out.extend(band_edges(0, SPLIT_STEPS))
    out.append(card(-SPLIT_HALF, SPLIT_HALF + 1, SPLIT_STEPS, stroke=True))
    out.append(caret(0, SPLIT_STEPS))
    out.extend(outline(-1, 1, t0))
    out.extend(outline(0, 0, t0 + 1))
    pad = PAD * CELL
    out.append(f"  \\node[anchor=south, font=\\scriptsize, text=ruleblue!85!black] at "
               f"({-SPLIT_HALF / 2 * CELL:.4f},{pad:.4f}) {{$\\mathrm{{LHP}}_y(c)$}};")
    out.append(f"  \\node[anchor=south, font=\\scriptsize, text=rulegold!80!black] at "
               f"({(SPLIT_HALF / 2 + 1) * CELL:.4f},{pad:.4f}) {{$\\mathrm{{RHP}}(R,c)$}};")
    out.append(f"  \\node[anchor=south, font=\\scriptsize, text=ruleink] at "
               f"({0.5 * CELL:.4f},{pad:.4f}) {{$c$}};")
    return "\n".join(out), t0


# --- Figure 2: capture, expansion, and a determined response ---------------

SHARP_ROW = [1, 1, 0, 0, 1, 0, 0, 0, 0, 0]
CAPTURE_STEPS = 14
CAPTURE_SHOW = 10
EXPAND_STEPS = 46
EXPAND_SHOW = 14
RESP_WORD = [1] * 9 + [0] * 19
RESP_STEPS = 2 * len(RESP_WORD) + 12
RESP_SHOW = 14


def rng_row(seed: int, n: int) -> list[int]:
    gen = random.Random(seed)
    return [gen.randint(0, 1) for _ in range(n)]


def capture_rows() -> list[list[int]]:
    row = SHARP_ROW + [0] * (CAPTURE_STEPS + CAPTURE_SHOW + 2)
    return driven(row, [1] * (CAPTURE_STEPS + 1))


def expand_rows() -> list[list[int]]:
    return driven(rng_row(30, EXPAND_SHOW + EXPAND_STEPS + 2), [1] * (EXPAND_STEPS + 1))


def response_rows(seed: int = 7) -> list[list[int]]:
    drive = [RESP_WORD[t % len(RESP_WORD)] for t in range(RESP_STEPS + 1)]
    return driven(rng_row(seed, RESP_SHOW + RESP_STEPS + 2), drive)


def half_line_panel(rows: list[list[int]], show: int, steps: int,
                    boxes: list[tuple[int, int, int]] = (), frozen: list[tuple[int, int, int]] = (),
                    ticks: list[tuple[int, str]] = (), read: list[int] = ()) -> str:
    out = [card(0, show + 1, steps, stroke=False)]
    for t in read:
        out.append(tint(1, 1, t, t, "rulegold!45"))
    for x0, x1, t0 in frozen:
        out.append(tint(x0, x1, t0, steps, "ruleblue!20"))
    out.extend(band(0, steps))
    for t in range(steps + 1):
        for x in range(0, show + 1):
            if rows[t][x]:
                out.append(cell(x, t, MARK + "!85!black" if x == 0 else INK))
    out.extend(band_edges(0, steps))
    out.append(card(0, show + 1, steps, stroke=True))
    for x0, x1, t in boxes:
        out.extend(outline(x0, x1, t))
    for t, text in ticks:
        out.append(tick(0, t, text))
    return "\n".join(out)


def first_capture(rows: list[list[int]]) -> int:
    return next(t for t in range(len(rows)) if rows[t][1:3] == [0, 1])


def frozen_staircase(steps: int, show: int) -> list[tuple[int, int, int]]:
    """Lemma (expanding region): cells 2k-1, 2k frozen from time 9k."""
    return [(2 * k - 1, 2 * k, 9 * k) for k in range(1, show // 2 + 1) if 9 * k <= steps]


def zero_times(word: list[int], steps: int) -> list[int]:
    return [t for t in range(steps + 1) if word[t % len(word)] == 0]


def capture_figure() -> tuple[str, str, str]:
    cap = capture_rows()
    t9 = first_capture(cap)
    a = half_line_panel(cap, CAPTURE_SHOW, CAPTURE_STEPS, boxes=[(1, 2, t9)],
                        ticks=[(0, "$0$"), (t9, f"${t9}$")])
    exp = expand_rows()
    b = half_line_panel(exp, EXPAND_SHOW, EXPAND_STEPS,
                        frozen=frozen_staircase(EXPAND_STEPS, EXPAND_SHOW),
                        ticks=[(9 * k, f"${9 * k}$") for k in range(0, 6)])
    resp = response_rows()
    p = len(RESP_WORD)
    starts = [t for t in range(RESP_STEPS + 1) if t % p == 9]
    c = half_line_panel(resp, RESP_SHOW, RESP_STEPS,
                        boxes=[(1, 1, t) for t in starts],
                        ticks=[(0, "$0$"), (9, "$9$"), (p, f"${p}$"), (p + 9, f"${p + 9}$"),
                               (2 * p, f"${2 * p}$")])
    return a, b, c


# --- Figure 3: status of the single-run words ------------------------------

def status_map() -> dict[tuple[int, int], str]:
    open_pc, open_all = residual_single_run_words()
    bstar = {1: 11, 2: 10, 3: 21, 4: 10, 5: 19, 6: 19, 7: 21, 8: 19}
    out = {}
    for a in range(1, 9):
        for b in range(1, 21):
            if (a, b) in open_all:
                out[(a, b)] = "open"
            elif (a, b) in open_pc:
                out[(a, b)] = "solver"
            elif b >= bstar[a]:
                out[(a, b)] = "cert"
            else:
                out[(a, b)] = "cone"
    return out


SMALL_PERIOD = {(1, 1), (1, 2), (2, 1), (1, 3), (2, 2), (3, 1)}
STYLE = {"cert": "fill=ruleblue!70!black", "cone": "fill=ruleblue!35",
         "solver": "fill=rulegold!55", "open": "fill=white"}


def status_figure() -> str:
    s, gap = 0.30, 0.04
    st = status_map()
    out = []
    for (a, b), kind in st.items():
        x, y = (b - 1) * s, -(a - 1) * s
        out.append(f"  \\filldraw[{STYLE[kind]}, draw=ruleblue!45, line width=0.3pt, rounded corners=0.6pt] "
                   f"({x + gap:.3f},{y - gap:.3f}) rectangle ({x + s - gap:.3f},{y - s + gap:.3f});")
        if (a, b) in SMALL_PERIOD:
            out.append(f"  \\fill[ruleink] ({x + s / 2:.3f},{y - s / 2:.3f}) circle (0.045);")
    for b in range(1, 21):
        out.append(f"  \\node[font=\\tiny, text=ruleink!80] at ({(b - 0.5) * s:.3f},{0.18:.3f}) {{{b}}};")
    for a in range(1, 9):
        out.append(f"  \\node[font=\\tiny, text=ruleink!80, anchor=east] at ({-0.04:.3f},{-(a - 0.5) * s:.3f}) {{{a}}};")
    out.append(f"  \\node[font=\\scriptsize, text=ruleblue!85!black] at ({10 * s:.3f},{0.45:.3f}) {{$b$}};")
    out.append(f"  \\node[font=\\scriptsize, text=ruleblue!85!black, anchor=east] at ({-0.30:.3f},{-4 * s:.3f}) {{$a$}};")
    legend = [("cert", "certified threshold"), ("cone", "exact cone"),
              ("solver", "replayed refutation"), ("open", "open")]
    lx = 20 * s + 0.35
    for i, (kind, text) in enumerate(legend):
        ly = -0.05 - i * 0.42
        out.append(f"  \\filldraw[{STYLE[kind]}, draw=ruleblue!45, line width=0.3pt, rounded corners=0.6pt] "
                   f"({lx:.3f},{ly:.3f}) rectangle ({lx + 0.22:.3f},{ly - 0.22:.3f});")
        out.append(f"  \\node[font=\\scriptsize, anchor=west] at ({lx + 0.27:.3f},{ly - 0.11:.3f}) {{{text}}};")
    ly = -0.05 - 4 * 0.42
    out.append(f"  \\fill[ruleink] ({lx + 0.11:.3f},{ly - 0.11:.3f}) circle (0.045);")
    out.append(f"  \\node[font=\\scriptsize, anchor=west] at ({lx + 0.27:.3f},{ly - 0.11:.3f}) {{period $\\le4$}};")
    return "\n".join(out)


# --- checks -----------------------------------------------------------------

def check() -> None:
    rows = lone_seed(SPLIT_STEPS + 1)
    for t in range(SPLIT_STEPS):
        c, c1 = rows[t].get(0, 0), rows[t + 1].get(0, 0)
        l, r = rows[t].get(-1, 0), rows[t].get(1, 0)
        assert l == c1 ^ c ^ ((1 - c) * r), t          # pin identity
    _, t0 = split_figure()
    assert rows[t0].get(0, 0) == 0 and rows[t0].get(1, 0) == 1

    cap = capture_rows()
    assert cap[8][1:3] == [1, 0] and first_capture(cap) == 9      # nine is sharp
    assert all(cap[t][1:3] == [0, 1] for t in range(9, CAPTURE_STEPS + 1))

    exp = expand_rows()
    for x0, x1, t0 in frozen_staircase(EXPAND_STEPS, EXPAND_SHOW):
        for t in range(t0, EXPAND_STEPS + 1):
            assert exp[t][x0:x1 + 1] == [0, 1], (x0, t)

    p = len(RESP_WORD)
    for seed in range(40):                       # response along Z(c) is the same every period
        resp = response_rows(seed)
        z = zero_times(RESP_WORD, RESP_STEPS)
        later = [t for t in z if t >= p]
        assert all(resp[t][1] == resp[t + p][1] for t in later if t + p <= RESP_STEPS), seed
    resp = response_rows()
    for t in zero_times(RESP_WORD, RESP_STEPS):
        if t >= 9:                               # 0 at each run's first zero, then 1
            assert resp[t][1] == (0 if t % p == 9 else 1), t

    st = status_map()
    kinds = [st[k] for k in st]
    assert kinds.count("open") == 83 and kinds.count("open") + kinds.count("solver") == 117
    print("figures: all claimed properties hold")


def emit(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    split, _ = split_figure()
    (out_dir / "fig-split.tex").write_text(split + "\n")
    a, b, c = capture_figure()
    (out_dir / "fig-capture.tex").write_text(a + "\n")
    (out_dir / "fig-expand.tex").write_text(b + "\n")
    (out_dir / "fig-response.tex").write_text(c + "\n")
    (out_dir / "fig-status.tex").write_text(status_figure() + "\n")
    print(f"figures: wrote TikZ fragments to {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "figures")
    args = parser.parse_args()
    check()
    if not args.check:
        emit(args.out)


if __name__ == "__main__":
    main()
