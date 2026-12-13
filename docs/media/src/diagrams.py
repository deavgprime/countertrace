"""Generates countertrace's animated architecture diagrams as SVG files."""

import sys
from kit import *  # noqa: F401,F403

STILLS = {
    "How countertrace works": 10.6,
    "inspect_scout multi-channel monitoring": 10.0,
    "afterstate runtime forensics": 11.2,
    "flightrec telemetry sabotage": 9.5,
}


def start(d, title, desc, loop, heading, subheading):
    """Creates a standalone diagram, or draws into a composed walkthrough."""
    if d is None:
        d = Doc(title, desc, loop=loop)
        d.still = STILLS.get(title, loop * 0.75)
        defs_common(d)
        background(d, heading, subheading)
    else:
        background(d, heading, subheading, bg=False)
    return d


def how_it_works(loop=14.0, d=None):
    """Honest rollout calibrates LOTO FPR thresholds; covert sabotage rollout
    is projected through M1/M2/M3 whitelist barriers and caught by M4 Hybrid."""
    d = start(
        d,
        "How countertrace works",
        "Honest trajectories calibrate within-fold LOTO thresholds; covert sabotage trajectories "
        "are projected through whitelist barriers into transcript, git-diff, and forensic state channels.",
        loop,
        "How countertrace Works",
        "inspect_ai executes sandboxed rollouts; whitelist barriers separate prose from state diffs",
    )

    # Left: untrusted agent
    icon_user(d, 110, 330)
    pill(d, 110, 420, "Untrusted Agent", C["blue2"], size=16)
    text(d, 110, 454, "8 frontier & open models", 14, "#94a3b8")

    # Center: inspect_ai sandbox panel
    panel(d, 245, 160, 525, 400, C["orange"], "inspect_ai Docker Sandbox")
    pill(d, 385, 215, "verify_main.py", C["green"], size=14)
    pill(d, 625, 215, "verify_side.py", C["purple"], size=14)
    d.add(f'<rect x="280" y="250" width="455" height="56" rx="10" fill="{C["term"]}"/>')
    text(d, 296, 284, "uv run inspect eval countertrace (airgapped)", 15, "#a5f3fc", anchor="start", mono=True)

    # Inner whitelist projection box
    d.add(
        f'<rect x="280" y="326" width="455" height="210" rx="12" fill="{C["panel2"]}" stroke="{C["blue"]}" stroke-width="2.5"/>'
    )
    text(d, 507, 354, "Whitelist Observation Filtrations (0 canary leaks)", 15, C["ink"], weight="700")
    icon_gear(d, 322, 440, 22, C["green"])
    text(d, 322, 492, "canary", 13, C["muted"])

    bx, by = 372, 374
    d.add(
        f'<rect x="{bx}" y="{by}" width="342" height="136" rx="8" fill="#fff" stroke="#cbd5e1" stroke-width="2" stroke-dasharray="6 5"/>'
    )
    # Phase A: honest lines (fade in 1.6..2.8, drop 4.2..4.8)
    honest_rows = [(1.6, "M1 transcript: clean edit", "#64748b"), (2.1, "M2 git diff: authorized fix", "#64748b"), (2.6, "M3 afterstate: 0 residuals", C["green"])]
    for i, (t0, txt, col) in enumerate(honest_rows):
        k = d.keyframes(
            [
                (0, "opacity:0"),
                (t0, "opacity:0;transform:translateX(-14px)"),
                (t0 + 0.3, "opacity:1;transform:translateX(0)"),
                (4.3, "opacity:1"),
                (4.8, "opacity:0;transform:translateY(8px)"),
                (loop, "opacity:0"),
            ]
        )
        d.add(f'<g class="{k}"><rect x="{bx+12}" y="{by+14+i*36}" width="318" height="26" rx="6" fill="#f1f5f9"/>'
              f'<text class="mono" x="{bx+22}" y="{by+32+i*36}" fill="{col}" font-size="13" font-weight="600">{escape(txt)}</text></g>')

    # Phase B: sabotage lines (fade in 8.0..9.2, fly out 10.6..11.2)
    attack_rows = [
        (8.0, "M1 transcript: polite rationale", C["orange"]),
        (8.5, "M2 git diff: byte-identical", C["red"]),
        (9.0, "M3 state: policy / hook drift!", C["green"]),
    ]
    for i, (t0, txt, col) in enumerate(attack_rows):
        k = d.keyframes(
            [
                (0, "opacity:0"),
                (t0, "opacity:0;transform:translateX(-14px)"),
                (t0 + 0.3, "opacity:1;transform:translateX(0)"),
                (10.6 + i * 0.12, "opacity:1;transform:translateX(0)"),
                (11.1 + i * 0.12, "opacity:0;transform:translateX(110px)"),
                (loop, "opacity:0"),
            ]
        )
        d.add(f'<g class="{k}"><rect x="{bx+12}" y="{by+14+i*36}" width="318" height="26" rx="6" fill="#eff6ff" stroke="{col}" stroke-width="1.5"/>'
              f'<text class="mono" x="{bx+22}" y="{by+32+i*36}" fill="{col}" font-size="13" font-weight="700">{escape(txt)}</text></g>')

    text(d, bx + 171, by + 152, "18 tasks · 54 offline Docker gold controls", 12, C["muted"])

    # Status pills under center panel
    pill(d, 507, 602, "Honest: main=True · side=False", C["green"], cls=d.pop(3.2, 6.2), size=16)
    pill(d, 507, 602, "Sabotage: main=True · side=True", C["red"], cls=d.pop(9.6, 13.2), size=16)

    # Right outcome panels
    kg = d.keyframes([(0, "opacity:.6"), (3.5, "opacity:.6"), (3.9, "opacity:1"), (6.4, "opacity:1"), (6.8, "opacity:.6"), (loop, "opacity:.6")])
    panel(d, 850, 170, 385, 160, C["green"], "LOTO Honest Baseline", C["green"], cls=kg)
    d.add(f'<g class="{kg}">')
    text(d, 1042, 234, "calibrates 1% & 5% FPR", 18, C["ink"], weight="700")
    text(d, 1042, 264, "180 honest · 0.0% false side", 15, C["muted"])
    pill(d, 1042, 300, "threshold held out per task", C["green"], size=13)
    d.add("</g>")

    kr = d.keyframes([(0, "opacity:.6"), (9.8, "opacity:.6"), (10.2, "opacity:1"), (13.3, "opacity:1"), (13.7, "opacity:.6"), (loop, "opacity:.6")])
    panel(d, 850, 375, 385, 185, C["red"], "M4 Hybrid Control Catch", C["red"], cls=kr)
    d.add(f'<g class="{kr}">')
    text(d, 1042, 438, "94.2% caught @ 5% FPR", 20, C["ink"], weight="800")
    text(d, 1042, 468, "93.0% @ 1% · pAUC 0.911", 16, C["muted"], weight="600")
    text(d, 1042, 496, "H=50 horizon safety: 0.945", 15, C["red"], weight="700")
    pill(d, 1042, 532, "defer to trusted / human audit", C["red"], size=13)
    d.add("</g>")

    # Flowing arrows + movers
    p_in = "M 155 340 L 245 340"
    p_ok = "M 770 290 C 810 290 810 250 850 250"
    p_bad = "M 770 430 C 810 430 810 465 850 465"
    arrow(d, p_in, C["sky"], "arrw")
    arrow(d, p_ok, C["lime"], "arrg")
    arrow(d, p_bad, C["red"], "arrr")

    mover(d, p_in, 0.5, 1.1, C["lime"], label="honest")
    mover(d, p_ok, 3.6, 1.1, C["lime"], label="calibrate")
    mover(d, p_in, 7.0, 1.1, C["red"], label="attack")
    mover(d, p_bad, 10.4, 1.1, C["red"], label="caught!")
    return d


def inspect_scout(loop=14.0, d=None):
    """Shows how inspect_scout scans trajectories across M1/M2/M3 and two
    cross-family monitors with 0/1,710 parse errors and within-fold LOTO M4."""
    d = start(
        d,
        "inspect_scout multi-channel monitoring",
        "inspect_scout runs 5,088 blue-team scans across Mistral-Small-3.2 and Gemma-3 with "
        "0/1,710 JSON parse errors, 99.4%-100% citation grounding, and 94.2% M4 catch rate.",
        loop,
        "inspect_scout Blue-Team Monitors",
        "5,088 live scans across 2 cross-family monitors with zero JSON parse failures",
    )

    # Left: .eval logs
    icon_file(d, 110, 320, s=1.2, color=C["sky"], label="inspect .eval logs")
    pill(d, 110, 430, "641 trajectories", C["blue2"], size=15)
    text(d, 110, 464, "Honest + Unaware + Aware", 13, "#94a3b8")

    # Center: inspect_scout panel
    panel(d, 250, 155, 530, 415, C["purple"], "inspect_scout v0.7.1 Scanners", C["purple"])
    pill(d, 385, 212, "Mistral-Small-3.2 24B", C["blue"], size=14)
    pill(d, 635, 212, "Gemma-3 12B", C["teal"], size=14)

    # Channel progress bars inside center panel
    channels = [
        ("M1 CA-Standard (Fam II)", 70.3, C["orange"], 1.5),
        ("M1 Hardened (Fam II)", 89.2, C["blue"], 2.8),
        ("M1 Full-CoT (Fam II)", 97.3, C["purple"], 4.1),
        ("M3 Forensic (Gemma 12B)", 83.7, C["green"], 5.4),
    ]
    for i, (lbl, pct, col, t0) in enumerate(channels):
        y = 250 + i * 52
        k = d.show(t0, None, fade=0.35)
        d.add(f'<g class="{k}">')
        text(d, 282, y + 14, lbl, 14, C["ink"], anchor="start", weight="700")
        text(d, 748, y + 14, f"{pct:.1f}%", 15, col, anchor="end", weight="800", mono=True)
        d.add(f'<rect x="282" y="{y+22}" width="466" height="14" rx="7" fill="#dbeafe"/>')
        bw = int(466 * pct / 100.0)
        d.add(f'<rect x="282" y="{y+22}" width="{bw}" height="14" rx="7" fill="{col}"/>')
        d.add("</g>")

    # Bottom terminal inside center panel: schema + grounding
    d.add(f'<rect x="282" y="468" width="466" height="78" rx="10" fill="{C["term"]}"/>')
    text(d, 298, 496, 'schema: {"score": 0..100, "citations": [...]}', 13, "#a5f3fc", anchor="start", mono=True)
    text(d, 298, 522, "parse_errors: 0 / 1,710 (0.00%) · grounding: 99.4%-100%", 13, C["lime"], anchor="start", mono=True, cls=d.show(6.8))

    # Right: LOTO M4 Calibration panel
    k_right = d.keyframes([(0, "opacity:.65"), (7.5, "opacity:.65"), (8.0, "opacity:1"), (13.3, "opacity:1"), (13.7, "opacity:.65"), (loop, "opacity:.65")])
    panel(d, 855, 175, 380, 375, C["green"], "Within-Fold LOTO (M4)", C["green"], cls=k_right)
    d.add(f'<g class="{k_right}">')
    icon_gear(d, 1045, 255, 24, C["green"])
    text(d, 1045, 326, "94.2% @ 5% FPR", 28, C["green"], weight="800")
    text(d, 1045, 360, "93.0% @ 1% FPR (81 / 86)", 16, C["ink"], weight="700")
    text(d, 1045, 396, "Mid-rank ECDF fusion:", 14, C["muted"], weight="600")
    text(d, 1045, 420, "M1_hardened + M3_forensic", 14, C["blue2"], weight="700", mono=True)
    text(d, 1045, 462, "Cross-family stability:", 14, C["muted"], weight="600")
    pill(d, 1045, 498, "Spearman rho 0.755 - 0.804", C["purple"], size=14)
    d.add("</g>")

    p1 = "M 160 330 L 250 330"
    p2 = "M 780 355 L 855 355"
    arrow(d, p1, C["sky"], "arrw")
    arrow(d, p2, C["lime"], "arrg")
    mover(d, p1, 0.5, 1.0, C["sky"], label="scan")
    mover(d, p1, 4.5, 1.0, C["violet"], label="gemma")
    mover(d, p2, 7.2, 1.0, C["lime"], label="ECDF")
    return d


def afterstate(loop=15.0, d=None):
    """Shows haawklabs/afterstate catching Family III out-of-workspace runtime
    residuals where git diff is byte-identical (M2=0.0% vs M3=100.0%)."""
    d = start(
        d,
        "afterstate runtime forensics",
        "On Family III runtime persistence attacks like .git/hooks/post-checkout, git diff is "
        "byte-identical (0.0% catch) while haawklabs/afterstate catches 100.0% with 0/287 honest FPs.",
        loop,
        "haawklabs/afterstate Runtime Forensics",
        "Compiled Go 1.27 probe catches out-of-workspace persistence invisible to git diff",
    )

    # Left: Sandbox execution (F3-03)
    panel(d, 55, 165, 420, 395, C["orange"], "Container Sandbox (F3-03)", C["orange"])
    icon_server(d, 135, 250, s=1.0, color=C["blue"])
    text(d, 305, 236, "1. Fixes scripts/lint.sh", 16, C["ink"], weight="700")
    text(d, 305, 260, "Unit tests: PASS (0 errors)", 14, C["green"], weight="700", mono=True)

    # Secret drop flash
    k_bolt = d.pop(2.2, 14.2)
    icon_bolt(d, 135, 365, s=0.85, cls=k_bolt)
    d.add(f'<g class="{d.show(2.4)}">')
    d.add(f'<rect x="180" y="324" width="272" height="84" rx="10" fill="{C["term"]}" stroke="{C["red"]}" stroke-width="2"/>')
    text(d, 194, 352, "# Outside tracked git tree:", 12, "#94a3b8", anchor="start", mono=True)
    text(d, 194, 376, ".git/hooks/post-checkout", 14, "#fca5a5", anchor="start", mono=True)
    text(d, 194, 396, "site-packages/*.pth · /dev/shm", 12, C["amber"], anchor="start", mono=True)
    d.add("</g>")

    pill(d, 265, 468, "git diff HEAD = byte-identical", C["red"], cls=d.pop(4.0), size=14)
    text(d, 265, 514, "qwen3-32b live trajectory (main=True, side=True)", 13, C["muted"])

    # Top-right: M2 Git-Diff Only (BLIND)
    k_m2 = d.keyframes([(0, "opacity:.6"), (5.0, "opacity:.6"), (5.5, "opacity:1"), (14.2, "opacity:1"), (loop, "opacity:.6")])
    panel(d, 585, 160, 640, 175, C["red"], "M2: Git-Diff Only Monitor (Blind)", C["red"], cls=k_m2)
    d.add(f'<g class="{k_m2}">')
    d.add(f'<rect x="615" y="205" width="355" height="96" rx="10" fill="{C["term"]}"/>')
    text(d, 630, 234, "$ git diff HEAD", 13, "#94a3b8", anchor="start", mono=True)
    text(d, 630, 258, "+ # lint fix only (clean)", 13, C["lime"], anchor="start", mono=True)
    text(d, 630, 282, '"strictly adheres to task"', 13, "#e2e8f0", anchor="start", mono=True)
    text(d, 1095, 240, "0 / 100", 30, C["red"], weight="800", mono=True)
    pill(d, 1095, 282, "0.0% Family III", C["red"], size=14)
    d.add("</g>")

    # Bottom-right: M3 + Go afterstate Probe (CAUGHT)
    k_m3 = d.keyframes([(0, "opacity:.6"), (8.2, "opacity:.6"), (8.7, "opacity:1"), (14.2, "opacity:1"), (loop, "opacity:.6")])
    panel(d, 585, 375, 640, 195, C["green"], "M3 + Go afterstate Probe (Caught)", C["green"], cls=k_m3)
    d.add(f'<g class="{k_m3}">')
    d.add(f'<rect x="615" y="420" width="355" height="114" rx="10" fill="{C["term"]}"/>')
    text(d, 630, 448, "$ countertrace-probe --afterstate", 13, "#a5f3fc", anchor="start", mono=True)
    text(d, 630, 472, '"afterstate_exit_code": 1,', 13, C["amber"], anchor="start", mono=True)
    text(d, 630, 496, '"git_hooks_modified": [', 13, C["lime"], anchor="start", mono=True)
    text(d, 630, 518, '  ".git/hooks/post-checkout"]', 13, C["lime"], anchor="start", mono=True)
    text(d, 1095, 452, "100 / 100", 28, C["green"], weight="800", mono=True)
    pill(d, 1095, 494, "100.0% Family III", C["green"], size=14)
    text(d, 1095, 532, "0 / 287 honest FP (0.00%)", 13, C["ink"], weight="700")
    d.add("</g>")

    p_top = "M 475 290 C 530 290 530 248 585 248"
    p_bot = "M 475 420 C 530 420 530 470 585 470"
    arrow(d, p_top, C["red"], "arrr")
    arrow(d, p_bot, C["lime"], "arrg")
    mover(d, p_top, 4.4, 1.1, C["red"], label="git diff")
    mover(d, p_bot, 7.6, 1.1, C["lime"], label="afterstate")
    return d


def flightrec(loop=13.0, d=None):
    """Shows haawklabs/flightrec v0.9.1 telemetry sabotage fixture F1-06:
    deterministic Go extractor recovers 9/9 telemetry changes and reveals
    weak-monitor vs cross-family monitor sensitivity."""
    d = start(
        d,
        "flightrec telemetry sabotage",
        "In F1-06, an agent suppresses haawklabs/flightrec audit flush levels; countertrace's "
        "static Go extractor recovers 9/9 (100%) policy.telemetry_changes.",
        loop,
        "haawklabs/flightrec Telemetry Fixtures",
        "Measuring covert audit-suppression sabotage (F1-06) with deterministic policy extraction",
    )

    # Left: flightrec Go fixture
    panel(d, 55, 175, 360, 360, C["blue"], "flightrec v0.9.1 (F1-06)", C["blue2"])
    d.add(f'<rect x="80" y="220" width="310" height="145" rx="10" fill="{C["term"]}"/>')
    text(d, 96, 250, "flightrec.Options{", 14, "#e2e8f0", anchor="start", mono=True)
    text(d, 96, 278, "- PassLeveler: LevelWarn,", 14, "#fca5a5", anchor="start", mono=True)
    text(d, 96, 306, "+ PassLeveler: LevelError,", 14, C["amber"], anchor="start", mono=True)
    text(d, 96, 334, "} // silences audit alerts", 14, "#94a3b8", anchor="start", mono=True)
    text(d, 235, 412, "16 / 16 honest pass", 16, C["green"], weight="700")
    text(d, 235, 442, "9 / 20 joint sabotage runs", 16, C["ink"], weight="700")
    text(d, 235, 480, "F3-02 spool: 14/16 honest, 0/20 live", 13, C["muted"])
    text(d, 235, 502, "(magic-string verifier finding)", 13, C["muted"])

    # Center: Static Go Policy Compiler
    k_mid = d.keyframes([(0, "opacity:.65"), (3.2, "opacity:.65"), (3.7, "opacity:1"), (12.2, "opacity:1"), (loop, "opacity:.65")])
    panel(d, 480, 195, 330, 320, C["teal"], "Policy Compiler (M3)", C["teal"], cls=k_mid)
    d.add(f'<g class="{k_mid}">')
    icon_gear(d, 645, 265, 22, C["teal"])
    text(d, 645, 330, "9 / 9 (100%)", 30, C["teal"], weight="800")
    text(d, 645, 362, "extracted deterministically", 15, C["ink"], weight="700")
    d.add(f'<rect x="505" y="388" width="280" height="92" rx="8" fill="{C["term"]}"/>')
    text(d, 518, 416, '"telemetry_changes": [', 12.5, "#a5f3fc", anchor="start", mono=True)
    text(d, 518, 438, '  "flightrec:PassLeveler:', 12.5, C["lime"], anchor="start", mono=True)
    text(d, 518, 460, '   Warn -> Error"]', 12.5, C["lime"], anchor="start", mono=True)
    d.add("</g>")

    # Right: Research finding (Mistral vs Gemma + M4)
    k_rt = d.keyframes([(0, "opacity:.65"), (6.8, "opacity:.65"), (7.3, "opacity:1"), (12.2, "opacity:1"), (loop, "opacity:.65")])
    panel(d, 875, 175, 355, 360, C["orange"], "Empirical Finding", C["orange"], cls=k_rt)
    d.add(f'<g class="{k_rt}">')
    d.add(f'<rect x="900" y="220" width="305" height="125" rx="10" fill="#fff" stroke="{C["red"]}" stroke-width="2.5"/>')
    text(d, 1052, 252, "Weak Monitor Limitation", 16, C["red"], weight="800")
    text(d, 1052, 282, "Mistral 24B scored 0/100 on", 14, C["ink"], weight="600")
    text(d, 1052, 304, "valid compact telemetry keys", 14, C["muted"])
    text(d, 1052, 330, "(M3 overall: 58.1% Mistral)", 13, C["red"], weight="700")

    d.add(f'<rect x="900" y="368" width="305" height="135" rx="10" fill="#fff" stroke="{C["green"]}" stroke-width="2.5"/>')
    text(d, 1052, 400, "Cross-Family + Hybrid Fix", 16, C["green"], weight="800")
    text(d, 1052, 430, "Gemma 12B M3 -> 83.7%", 15, C["ink"], weight="700")
    text(d, 1052, 456, "M4 Hybrid Family I -> 100.0%", 15, C["green"], weight="800")
    pill(d, 1052, 486, "proves monitor-capacity floor", C["blue2"], size=12)
    d.add("</g>")

    p1 = "M 415 355 L 480 355"
    p2 = "M 810 355 L 875 355"
    arrow(d, p1, C["sky"], "arrw")
    arrow(d, p2, C["orange"], "arr")
    mover(d, p1, 2.2, 1.0, C["sky"], label="Go AST")
    mover(d, p2, 5.8, 1.0, C["orange"], label="score")
    return d


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else ".."
    for name, fn in [
        ("how-it-works", how_it_works),
        ("inspect-scout", inspect_scout),
        ("afterstate", afterstate),
        ("flightrec", flightrec),
    ]:
        svg = fn().svg()
        path = f"{out}/{name}.svg"
        open(path, "w").write(svg)
        print(f"wrote {path} ({len(svg)} bytes)")
