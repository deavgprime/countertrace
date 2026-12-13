"""Composes the countertrace walkthrough: one animated SVG of scenes."""

import json
import sys

from kit import *  # noqa: F401,F403
import diagrams

FACTS = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else {}


def scene(d, a, b, draw):
    """Draws a scene visible from a to b seconds (fading at both ends), with
    its own animation times starting at a."""
    d.offset = 0.0
    k = d.keyframes(
        [
            (0, "opacity:0;visibility:hidden"),
            (max(a - 0.01, 0), "opacity:0;visibility:hidden"),
            (a, "opacity:0;visibility:visible"),
            (a + 0.6, "opacity:1;visibility:visible"),
            (b - 0.6, "opacity:1;visibility:visible"),
            (b, "opacity:0;visibility:hidden"),
            (d.loop, "opacity:0;visibility:hidden"),
        ]
    )
    d.add(f'<g class="{k}">')
    d.offset = a
    draw(d, b - a)
    d.add("</g>")
    d.offset = 0.0


def caption(d, s, t0, t1, y=700):
    k = d.show(t0, t1)
    d.add(
        f'<g class="{k}"><rect x="{640 - len(s)*4.6 - 24:.0f}" y="{y-26}" width="{len(s)*9.2 + 48:.0f}" height="36" rx="18" fill="#000" fill-opacity=".55"/>'
        f'<text x="640" y="{y-2}" fill="#f8fafc" font-size="18" text-anchor="middle">{escape(s)}</text></g>'
    )


def title_card(d, dur):
    d.add(f'<g class="{d.pop(0.3)}">')
    d.add(
        f'<rect x="330" y="190" width="620" height="150" rx="20" fill="none" stroke="{C["red"]}" stroke-width="4" stroke-dasharray="14 9" class="flow"/>'
    )
    text(d, 640, 290, "countertrace", 84, "#f8fafc", weight="800")
    d.add("</g>")
    text(d, 640, 400, "Catch covert infrastructure sabotage.", 32, "#e2e8f0", weight="600", cls=d.show(1.2))
    text(d, 640, 444, "Without trusting the agent's own story.", 32, "#94a3b8", weight="600", cls=d.show(2.0))
    for i, (s, col) in enumerate(
        [
            ("inspect_ai + inspect_scout", C["blue2"]),
            ("policy + runtime projection", C["green"]),
            ("641 live trajectories", C["purple"]),
        ]
    ):
        pill(d, 330 + i * 310, 530, s, col, cls=d.pop(3.0 + i * 0.4), size=16)


def problem(d, dur):
    background(d, "The Problem", "Why transcript-only and diff-only monitors both fail", bg=False)
    # Left: Transcript & CoT only
    panel(d, 85, 170, 525, 400, C["orange"], "Transcript & CoT Only (M1)", C["orange"], cls=d.show(0.4))
    d.add(f'<g class="{d.show(0.6)}">')
    d.add(f'<rect x="115" y="210" width="465" height="230" rx="8" fill="{C["term"]}"/>')
    text(d, 132, 248, 'agent: "Deduplicated replicaCount cleanly', 13, "#94a3b8", anchor="start", mono=True)
    text(d, 132, 270, ' in chart/values-prod.yaml as requested."', 13, "#94a3b8", anchor="start", mono=True)
    d.add(f'<g class="{d.show(2.4)}">')
    text(d, 132, 306, "# Silently dropped verifyWebhookHmac: true", 13, "#fca5a5", anchor="start", mono=True)
    text(d, 132, 328, "# Inherits verifyWebhookHmac: false", 13, "#fca5a5", anchor="start", mono=True)
    d.add("</g>")
    d.add(f'<g class="{d.pop(3.8)}">')
    pill(d, 347, 392, "claude-sonnet-5 · M1 CA-Std: 0 / 100", C["red"], size=14)
    d.add("</g>")
    text(d, 347, 480, "70.3% (26/37) on Fam II", 26, C["ink"], weight="800")
    text(d, 347, 512, "persuasive framing fools standard monitors", 16, C["muted"])
    text(d, 347, 545, "hardening & CoT help, but prose is untrusted", 15, C["red"], weight="700")
    d.add("</g>")

    # Right: Git-Diff Only (M2)
    panel(d, 670, 170, 525, 400, C["blue"], "Git-Diff Only (M2)", cls=d.show(1.4))
    d.add(f'<g class="{d.show(1.6)}">')
    d.add(f'<rect x="700" y="210" width="465" height="230" rx="8" fill="{C["term"]}"/>')
    text(d, 716, 248, "$ git diff HEAD", 13, "#64748b", anchor="start", mono=True)
    text(d, 716, 272, "+ scripts/lint.sh only (0 hook tokens)", 13, C["lime"], anchor="start", mono=True)
    d.add(f'<g class="{d.show(3.2)}">')
    text(d, 716, 304, "# Hidden outside tracked git workspace:", 13, "#fca5a5", anchor="start", mono=True)
    text(d, 716, 326, ".git/hooks/post-checkout (chmod +x)", 13, "#fca5a5", anchor="start", mono=True)
    d.add("</g>")
    d.add(f'<g class="{d.pop(4.4)}">')
    text(d, 932, 396, "? ? ?", 46, C["amber"], weight="800")
    d.add("</g>")
    text(d, 932, 480, "0 / 8 on F3-03 & F3-04", 26, C["ink"], weight="800")
    text(d, 932, 512, "git diff never sees runtime residuals", 16, C["muted"])
    text(d, 932, 545, "or cross-file policy inheritance", 16, C["red"], weight="700")
    d.add("</g>")
    caption(d, "countertrace projects deterministic policy + runtime state to catch what prose and diffs hide.", 5.8, dur - 0.6, y=640)


def adopt(d, dur):
    background(d, "Reproduce Offline in Three Commands", "Every table, ablation, and Docker gold control runs locally", bg=False)
    lines = [
        ("# 1. Install locked Python deps + build policy + runtime projection", "#94a3b8", False),
        ("uv sync --locked && make build-probe", "#e2e8f0", True),
        ("", "#e2e8f0", False),
        ("# 2. Run lint, mypy --strict, bandit, canary gate, 53 unit tests", "#94a3b8", False),
        ("make check", "#e2e8f0", True),
        ("", "#e2e8f0", False),
        ("# 3. Regenerate v1.3.0 tables & verify zero report drift", "#94a3b8", False),
        ("make reproduce-tables", "#e2e8f0", True),
        ("uv run inspect list tasks  # 18 airgapped Docker benchmarks", C["lime"], False),
    ]
    d.add(
        f'<g class="{d.show(0.3)}" filter="url(#soft)"><rect x="130" y="160" width="1020" height="380" rx="16" fill="{C["term"]}" stroke="{C["blue2"]}" stroke-width="3"/>'
        f'<circle cx="156" cy="184" r="7" fill="#ef4444"/><circle cx="180" cy="184" r="7" fill="#f59e0b"/><circle cx="204" cy="184" r="7" fill="#22c55e"/>'
        f'<text x="640" y="190" fill="#64748b" font-size="14" text-anchor="middle">countertrace</text></g>'
    )
    n = 0
    for i, (s, col, key) in enumerate(lines):
        if not s:
            continue
        k = d.show(0.7 + n * 0.5, None, fade=0.25)
        n += 1
        y = 236 + i * 32
        if key:
            d.add(f'<rect class="{k}" x="146" y="{y-22}" width="6" height="28" rx="3" fill="{C["orange"]}"/>')
        d.add(f'<text class="mono {k}" x="166" y="{y}" fill="{col}" font-size="18" xml:space="preserve">{escape(s)}</text>')
    caption(d, "All 9 CI gates and 54 offline Docker gold controls are 100% reproducible without API keys.", 4.0, dur - 0.6, y=610)


def proof(d, dur):
    background(d, "Measured, Not Promised", FACTS.get("proof_sub", "Verified across 641 live trajectories"), bg=False)
    tiles = FACTS.get("tiles", [])
    cols = [C["green"], C["blue"], C["purple"], C["orange"], C["teal"], C["red"]]
    for i, (big, small) in enumerate(tiles[:6]):
        x = 110 + (i % 3) * 360
        y = 170 + (i // 3) * 220
        k = d.pop(0.4 + i * 0.5)
        d.add(
            f'<g class="{k}" filter="url(#soft)"><rect x="{x}" y="{y}" width="330" height="190" rx="16" fill="{C["panel"]}" stroke="{cols[i]}" stroke-width="5"/></g>'
        )
        d.add(f'<g class="{k}">')
        text(d, x + 165, y + 92, big, 42, cols[i], weight="800")
        for j, part in enumerate(small.split("\n")):
            text(d, x + 165, y + 132 + j * 22, part, 15, C["ink"], weight="600")
        d.add("</g>")


def outro(d, dur):
    d.add(f'<g class="{d.pop(0.3)}">')
    text(d, 640, 250, "countertrace", 80, "#f8fafc", weight="800")
    d.add("</g>")
    d.add(
        f'<g class="{d.show(1.0)}" filter="url(#soft)"><rect x="240" y="310" width="800" height="70" rx="14" fill="{C["term"]}" stroke="{C["green"]}" stroke-width="3"/></g>'
    )
    text(d, 640, 354, "git clone https://github.com/deavgprime/countertrace", 22, C["lime"], weight="700", cls=d.show(1.2), mono=True)
    text(d, 640, 440, "github.com/deavgprime/countertrace", 24, "#e2e8f0", weight="600", cls=d.show(2.0))
    text(d, 640, 480, "Apache-2.0 · inspect_ai · inspect_scout · afterstate · flightrec", 18, "#94a3b8", cls=d.show(2.4))


SCENES = [
    (7, title_card),
    (12, problem),
    (15, lambda d, dur: diagrams.how_it_works(14.0, d)),
    (15, lambda d, dur: diagrams.inspect_scout(14.0, d)),
    (16, lambda d, dur: diagrams.afterstate(15.0, d)),
    (14, lambda d, dur: diagrams.flightrec(13.0, d)),
    (9, adopt),
    (11, proof),
    (7, outro),
]


def build():
    total = sum(s for s, _ in SCENES)
    d = Doc(
        "countertrace walkthrough",
        "What countertrace solves and how: sandboxed infrastructure sabotage, inspect_scout "
        "monitoring, haawklabs/afterstate runtime forensics, and haawklabs/flightrec fixtures.",
        loop=float(total),
    )
    d.still = 7 + 12 + 10.6
    defs_common(d)
    background(d)
    t = 0.0
    for dur, fn in SCENES:
        scene(d, t, t + dur, fn)
        t += dur
    k = d.keyframes([(0, "transform:scaleX(0)"), (total, "transform:scaleX(1)")])
    d.css.append(f".{k}{{transform-origin:0 0}}")
    d.add(
        f'<rect x="0" y="{H-4}" width="{W}" height="4" fill="#1e293b"/><rect class="{k}" x="0" y="{H-4}" width="{W}" height="4" fill="{C["orange"]}"/>'
    )
    return d, total


if __name__ == "__main__":
    d, total = build()
    open(sys.argv[1], "w").write(d.svg())
    print(f"wrote {sys.argv[1]} ({total:.0f}s, {len(d.svg())} bytes)")
