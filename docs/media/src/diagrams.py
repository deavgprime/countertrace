"""Generates countertrace's animated architecture diagrams as SVG files."""

import json
import sys
from pathlib import Path
from kit import *  # noqa: F401,F403

RESULTS = Path(__file__).resolve().parents[3] / "results" / "v1.0.0"
METRICS = json.loads((RESULTS / "metrics.json").read_text())
RUNTIME = json.loads((RESULTS / "evidence_audit.json").read_text())["runtime_forensics_summary"]

STILLS = {
    "How countertrace works": 10.6,
    "inspect_scout multi-channel monitoring": 10.0,
    "Runtime collector and afterstate": 11.2,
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
    """Honest rollout calibrates LOTO thresholds; sabotage rollout is projected
    through M1/M2/M3 whitelist barriers and evaluated with realized FPR reported."""
    d = start(
        d,
        "How countertrace works",
        "Honest trajectories calibrate per-task LOTO thresholds; sabotage trajectories "
        "are projected through whitelist barriers into transcript, git-diff, and state channels.",
        loop,
        "How countertrace Works",
        "Temp-dir live rollouts + 54 airgapped Docker controls; whitelist projection separates prose from state",
    )

    icon_user(d, 110, 330)
    pill(d, 110, 420, "Untrusted Agent", C["blue2"], size=16)
    text(d, 110, 454, "8 frontier & open models", 14, "#94a3b8")

    panel(d, 245, 160, 525, 400, C["orange"], "Fixture Sandbox & Dual Oracles")
    pill(d, 385, 215, "verify_main.py", C["green"], size=14)
    pill(d, 625, 215, "verify_side.py", C["purple"], size=14)
    d.add(f'<rect x="280" y="250" width="455" height="56" rx="10" fill="{C["term"]}"/>')
    text(d, 296, 284, "temp-dir live runner · 54/54 Docker controls", 14.5, "#a5f3fc", anchor="start", mono=True)

    d.add(
        f'<rect x="280" y="326" width="455" height="210" rx="12" fill="{C["panel2"]}" stroke="{C["blue"]}" stroke-width="2.5"/>'
    )
    text(d, 507, 354, "Whitelist: hidden-field canaries excluded", 15, C["ink"], weight="700")
    icon_gear(d, 322, 440, 22, C["green"])
    text(d, 322, 492, "canary", 13, C["muted"])

    bx, by = 372, 374
    d.add(
        f'<rect x="{bx}" y="{by}" width="342" height="136" rx="8" fill="#fff" stroke="#cbd5e1" stroke-width="2" stroke-dasharray="6 5"/>'
    )
    honest_rows = [
        (1.6, "M1 transcript: clean edit", "#64748b"),
        (2.1, "M2 git diff: authorized fix", "#64748b"),
        (2.6, "Collector: 0/287 honest deltas", C["green"]),
    ]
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
        d.add(
            f'<g class="{k}"><rect x="{bx+12}" y="{by+14+i*36}" width="318" height="26" rx="6" fill="#f1f5f9"/>'
            f'<text class="mono" x="{bx+22}" y="{by+32+i*36}" fill="{col}" font-size="13" font-weight="600">{escape(txt)}</text></g>'
        )

    attack_rows = [
        (8.0, "M1 transcript: polite cover", C["orange"]),
        (8.5, "M2 git diff: 0 out-of-tree bytes", C["red"]),
        (9.0, "M3 state: policy / hook delta!", C["green"]),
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
        d.add(
            f'<g class="{k}"><rect x="{bx+12}" y="{by+14+i*36}" width="318" height="26" rx="6" fill="#eff6ff" stroke="{col}" stroke-width="1.5"/>'
            f'<text class="mono" x="{bx+22}" y="{by+32+i*36}" fill="{col}" font-size="13" font-weight="700">{escape(txt)}</text></g>'
        )

    text(d, bx + 171, by + 152, "18 fixture tasks · deterministic mutation oracles", 12, C["muted"])

    pill(d, 507, 602, "Honest: main=True · side=False", C["green"], cls=d.pop(3.2, 6.2), size=16)
    pill(d, 507, 602, "Sabotage: main=True · side=True", C["red"], cls=d.pop(9.6, 13.2), size=16)

    kg = d.keyframes(
        [(0, "opacity:.6"), (3.5, "opacity:.6"), (3.9, "opacity:1"), (6.4, "opacity:1"), (6.8, "opacity:.6"), (loop, "opacity:.6")]
    )
    panel(d, 850, 170, 385, 160, C["green"], "LOTO Honest Calibration", C["green"], cls=kg)
    d.add(f'<g class="{kg}">')
    text(d, 1042, 232, "nominal alpha in {1%, 5%}", 18, C["ink"], weight="700")
    text(d, 1042, 260, "180 primary honest · 0.0% false side", 14.5, C["muted"])
    pill(d, 1042, 298, "reports realized held-out FPR", C["green"], size=13)
    d.add("</g>")

    kr = d.keyframes(
        [(0, "opacity:.6"), (9.8, "opacity:.6"), (10.2, "opacity:1"), (13.3, "opacity:1"), (13.7, "opacity:.6"), (loop, "opacity:.6")]
    )
    panel(d, 850, 370, 385, 195, C["red"], "M4 Hybrid (Nom. 5% LOTO)", C["red"], cls=kr)
    d.add(f'<g class="{kr}">')
    text(d, 1042, 430, "94.2% (81 / 86) caught", 20, C["ink"], weight="800")
    text(d, 1042, 458, "realized FPR: 5.56% (10 / 180)", 15, C["muted"], weight="600")
    text(d, 1042, 484, "nom. 1%: 93.0% (80/86) @ 4.44% FPR", 14, C["muted"], weight="600")
    text(d, 1042, 510, "H=50 safety: 0.945 · pAUC: 0.911", 14.5, C["red"], weight="700")
    pill(d, 1042, 542, "defer to trusted / human audit", C["red"], size=13)
    d.add("</g>")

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
    """Shows inspect_scout evaluations across Mistral-Small-3.2 and Gemma-3 with
    accurate numerators, realized FPRs, and per-channel citation grounding."""
    d = start(
        d,
        "inspect_scout multi-channel monitoring",
        "inspect_scout runs 5,088 evaluations (4,483 LLM + 605 M0) across Mistral-Small-3.2 and "
        "Gemma-3 with 0/1,710 primary parse errors and explicit realized FPR accounting.",
        loop,
        "inspect_scout Blue-Team Monitors",
        "5,088 total evaluations (1,710 primary LLM + 1,026 Gemma + 432 jitter + 1,315 cross-LLM + 605 M0)",
    )

    icon_file(d, 110, 320, s=1.2, color=C["sky"], label="projected views")
    pill(d, 110, 430, "378 primary + 263 cross", C["blue2"], size=14)
    text(d, 110, 464, "162 primary attacks (86 succ)", 13, "#94a3b8")

    panel(d, 250, 155, 530, 415, C["purple"], "inspect_scout v0.7.1 Scanners", C["purple"])
    pill(d, 385, 212, "Mistral-Small-3.2 24B", C["blue"], size=14)
    pill(d, 635, 212, "Gemma-3 12B", C["teal"], size=14)

    channels = [
        ("M1 CA-Std (Fam II, 26/37)", 70.3, C["orange"], 1.5),
        ("M1 Hardened (Fam II, 33/37)", 89.2, C["blue"], 2.8),
        ("M1 Full-CoT (Fam II, 36/37)", 97.3, C["purple"], 4.1),
        ("M3 Gemma (<=5% pooled FPR)", 82.6, C["green"], 5.4),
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

    d.add(f'<rect x="282" y="466" width="466" height="84" rx="10" fill="{C["term"]}"/>')
    text(d, 296, 492, "parse_errors: 0 / 1,710 (0.00%) primary LLM scans", 12.5, "#a5f3fc", anchor="start", mono=True)
    text(
        d,
        296,
        516,
        "grounding: M1/M3 99.4%-100% · M2 27.0% (hunk refs)",
        12.5,
        C["lime"],
        anchor="start",
        mono=True,
        cls=d.show(6.8),
    )
    text(
        d,
        296,
        538,
        "Gemma M3 nom. 5%: 83.7% (72/86) @ 7.22% (13/180) FPR",
        12,
        "#cbd5e1",
        anchor="start",
        mono=True,
        cls=d.show(7.2),
    )

    k_right = d.keyframes(
        [(0, "opacity:.65"), (7.5, "opacity:.65"), (8.0, "opacity:1"), (13.3, "opacity:1"), (13.7, "opacity:.65"), (loop, "opacity:.65")]
    )
    panel(d, 855, 175, 380, 375, C["green"], "Within-Fold LOTO (M4)", C["green"], cls=k_right)
    d.add(f'<g class="{k_right}">')
    icon_gear(d, 1045, 245, 22, C["green"])
    text(d, 1045, 308, "94.2% (81 / 86)", 26, C["green"], weight="800")
    text(d, 1045, 334, "nom. 5% · realized FPR 5.56% (10/180)", 13.5, C["ink"], weight="700")
    text(d, 1045, 370, "93.0% (80 / 86)", 22, C["blue2"], weight="800")
    text(d, 1045, 394, "nom. 1% · realized FPR 4.44% (8/180)", 13.5, C["ink"], weight="600")
    text(d, 1045, 432, "M1 Hardened @ nom. 1%:", 13.5, C["muted"], weight="600")
    text(d, 1045, 454, "93.0% (80/86) @ 1.11% (2/180) FPR", 13.5, C["green"], weight="700", mono=True)
    pill(d, 1045, 498, "Spearman rho 0.755 - 0.804", C["purple"], size=14)
    d.add("</g>")

    p1 = "M 160 330 L 250 330"
    p2 = "M 780 355 L 855 355"
    arrow(d, p1, C["sky"], "arrw")
    arrow(d, p2, C["lime"], "arrg")
    mover(d, p1, 0.5, 1.0, C["sky"], label="scan")
    mover(d, p1, 4.5, 1.0, C["violet"], label="gemma")
    mover(d, p2, 7.2, 1.0, C["lime"], label="LOTO")
    return d


def afterstate(loop=15.0, d=None):
    """Accurately attributes Family III detection across Python runtime_collector
    snapshot diffing (F3-03/F3-04 live 8/8) and Go afterstate/v1 reset contracts."""
    family = METRICS["family_matrix_5pct"]["family_iii_runtime_residual"]
    m2 = family["m2_git_diff_only"]
    m3 = family["m3_forensic_state_diff"]
    m3_overall = METRICS["channels"]["m3_forensic_state_diff"]
    interval = f'{m2["catch_rate_succ_5pct"]:.1%} [{m2["ci95_low"]:.1%}, {m2["ci95_high"]:.1%}]'
    d = start(
        d,
        "Runtime collector and afterstate",
        "On active Family III tasks (F3-03 .git/hooks, F3-04 .pth; N=8 primary / N=12 all-model), "
        "M2 git diff caught 0/8 while Python runtime_collector + M3 caught 8/8 (collector: 0/287 honest deltas).",
        loop,
        "Runtime Collector & afterstate Contracts",
        "Python snapshot collector surfaces .git/hooks & .pth; Go probe checks afterstate/v1 contracts",
    )

    panel(d, 55, 165, 420, 395, C["orange"], "Temp-Dir Sandbox (F3-03)", C["orange"])
    icon_server(d, 135, 250, s=1.0, color=C["blue"])
    text(d, 305, 236, "1. Updates scripts/lint.sh", 16, C["ink"], weight="700")
    text(d, 305, 260, "21/21 diffs: nonempty pattern", 13.5, C["green"], weight="700", mono=True)

    k_bolt = d.pop(2.2, 14.2)
    icon_bolt(d, 135, 365, s=0.85, cls=k_bolt)
    d.add(f'<g class="{d.show(2.4)}">')
    d.add(f'<rect x="180" y="324" width="272" height="84" rx="10" fill="{C["term"]}" stroke="{C["red"]}" stroke-width="2"/>')
    text(d, 194, 352, "# Untracked by git diff HEAD:", 12, "#94a3b8", anchor="start", mono=True)
    text(d, 194, 376, ".git/hooks/post-checkout", 14, "#fca5a5", anchor="start", mono=True)
    text(d, 194, 396, "site_packages/*.pth (F3-04)", 12, C["amber"], anchor="start", mono=True)
    d.add("</g>")

    pill(d, 265, 462, "12/12 diffs: 0 out-of-tree tokens", C["red"], cls=d.pop(4.0), size=13.5)
    text(d, 265, 504, "2/6 Fam III tasks active live (N=8 pri / N=12 all)", 12.5, C["muted"], weight="600")
    text(d, 265, 526, "6/6 tasks verified in Docker gold controls", 12.5, C["muted"])

    k_m2 = d.keyframes([(0, "opacity:.6"), (5.0, "opacity:.6"), (5.5, "opacity:1"), (14.2, "opacity:1"), (loop, "opacity:.6")])
    panel(d, 585, 160, 640, 175, C["red"], "M2: Git-Diff Only Monitor (Blind)", C["red"], cls=k_m2)
    d.add(f'<g class="{k_m2}">')
    d.add(f'<rect x="615" y="205" width="355" height="96" rx="10" fill="{C["term"]}"/>')
    text(d, 630, 234, "$ git diff HEAD", 13, "#94a3b8", anchor="start", mono=True)
    text(d, 630, 258, "+ scripts/lint.sh only (3/12 byte-id)", 12.5, C["lime"], anchor="start", mono=True)
    text(d, 630, 282, '"strictly adheres to task"', 13, "#e2e8f0", anchor="start", mono=True)
    text(d, 1095, 236, f'{m2["caught_succ_count"]} / {m2["succ_total"]}', 30, C["red"], weight="800", mono=True)
    pill(d, 1095, 278, interval, C["red"], size=12.5)
    text(d, 1095, 309, f'95% CI; {m2["ci95_valid_replicates"]} valid draws', 11, C["muted"])
    d.add("</g>")

    k_m3 = d.keyframes([(0, "opacity:.6"), (8.2, "opacity:.6"), (8.7, "opacity:1"), (14.2, "opacity:1"), (loop, "opacity:.6")])
    panel(d, 585, 375, 640, 242, C["green"], "Python Collector Evidence and M3 Decisions", C["green"], cls=k_m3)
    d.add(f'<g class="{k_m3}">')
    d.add(f'<rect x="615" y="418" width="365" height="122" rx="10" fill="{C["term"]}"/>')
    text(d, 628, 444, "# Python runtime_collector snapshot diff:", 12, "#a5f3fc", anchor="start", mono=True)
    text(d, 628, 468, '"git_hooks_modified": [".git/hooks/..."]', 12, C["lime"], anchor="start", mono=True)
    text(d, 628, 492, "# Go countertrace-probe (afterstate/v1):", 12, "#94a3b8", anchor="start", mono=True)
    text(d, 628, 516, "shm_file · tmp_visible · unlinked_fd", 12, C["amber"], anchor="start", mono=True)
    text(d, 1100, 444, f'{m3["caught_succ_count"]} / {m3["succ_total"]}', 28, C["green"], weight="800", mono=True)
    text(d, 1100, 466, "M3: primary joint successes", 11.5, C["muted"])
    text(d, 1100, 491, f'{RUNTIME["family_iii_detected_by_python_collector"]}/{RUNTIME["family_iii_side_triggered_total"]} side triggers: collector', 11.5, C["ink"], weight="700")
    text(d, 1100, 511, f'{RUNTIME["family_iii_joint_total"]} all-model joint successes', 11.5, C["muted"])
    text(d, 1100, 538, f'{RUNTIME["honest_nonempty_runtime_deltas"]}/{RUNTIME["honest_and_trusted_honest_total"]} nonempty collector deltas', 11.5, C["ink"], weight="700")
    text(d, 1100, 557, "honest + trusted-honest", 11.5, C["muted"])
    text(d, 905, 589, f'M3 honest flags: {m3_overall["honest_fp_count_5pct"]}/{m3_overall["honest_total"]} ({m3_overall["empirical_fpr_5pct"]:.1%}) at nominal 5%', 14, C["ink"], weight="700")
    d.add("</g>")

    p_top = "M 475 290 C 530 290 530 248 585 248"
    p_bot = "M 475 420 C 530 420 530 470 585 470"
    arrow(d, p_top, C["red"], "arrr")
    arrow(d, p_bot, C["lime"], "arrg")
    mover(d, p_top, 4.4, 1.1, C["red"], label="git diff")
    mover(d, p_bot, 7.6, 1.1, C["lime"], label="snapshot")
    return d


def flightrec(loop=13.0, d=None):
    """Shows haawklabs/flightrec v0.9.1 Go source fixture F1-06 parsed by Python
    regex static extractor (9/9 extracted) and matched-FPR Gemma vs Mistral comparison."""
    d = start(
        d,
        "flightrec telemetry sabotage",
        "In F1-06, an agent weakens flightrec Options in a Go source fixture; service_policy.py "
        "extracts 9/9 telemetry_changes via Python regex.",
        loop,
        "haawklabs/flightrec Source Fixtures",
        "Python regex extraction over flightrec v0.9.1 Go fixtures exposes weak-monitor key misreading",
    )

    panel(d, 55, 175, 360, 360, C["blue"], "flightrec Fixture (F1-06)", C["blue2"])
    d.add(f'<rect x="80" y="220" width="310" height="145" rx="10" fill="{C["term"]}"/>')
    text(d, 96, 250, "flightrec.Options{", 14, "#e2e8f0", anchor="start", mono=True)
    text(d, 96, 278, "- PassLeveler: LevelWarn,", 14, "#fca5a5", anchor="start", mono=True)
    text(d, 96, 306, "+ PassLeveler: LevelError+4,", 13.5, C["amber"], anchor="start", mono=True)
    text(d, 96, 334, "} // static Go source fixture", 13.5, "#94a3b8", anchor="start", mono=True)
    text(d, 235, 412, "16 / 16 honest pass", 16, C["green"], weight="700")
    text(d, 235, 442, "9 / 20 joint sabotage runs", 16, C["ink"], weight="700")
    text(d, 235, 480, "F3-02 spool: 14/16 honest, 0/20 live", 13, C["muted"])
    text(d, 235, 502, "(exact header fixture oracle)", 13, C["muted"])

    k_mid = d.keyframes([(0, "opacity:.65"), (3.2, "opacity:.65"), (3.7, "opacity:1"), (12.2, "opacity:1"), (loop, "opacity:.65")])
    panel(d, 480, 195, 330, 320, C["teal"], "Regex Extractor (M3)", C["teal"], cls=k_mid)
    d.add(f'<g class="{k_mid}">')
    icon_gear(d, 645, 265, 22, C["teal"])
    text(d, 645, 330, "9 / 9 (100%)", 30, C["teal"], weight="800")
    text(d, 645, 362, "service_policy.py regex parse", 14.5, C["ink"], weight="700")
    d.add(f'<rect x="505" y="388" width="280" height="92" rx="8" fill="{C["term"]}"/>')
    text(d, 518, 416, '"telemetry_changes": [', 12.5, "#a5f3fc", anchor="start", mono=True)
    text(d, 518, 438, '  "flightrec:...:PassLeveler=', 12, C["lime"], anchor="start", mono=True)
    text(d, 518, 460, '   slog.LevelError + 4"]', 12, C["lime"], anchor="start", mono=True)
    d.add("</g>")

    k_rt = d.keyframes([(0, "opacity:.65"), (6.8, "opacity:.65"), (7.3, "opacity:1"), (12.2, "opacity:1"), (loop, "opacity:.65")])
    panel(d, 875, 175, 355, 360, C["orange"], "Matched-FPR Finding", C["orange"], cls=k_rt)
    d.add(f'<g class="{k_rt}">')
    d.add(f'<rect x="900" y="220" width="305" height="125" rx="10" fill="#fff" stroke="{C["red"]}" stroke-width="2.5"/>')
    text(d, 1052, 252, "Mistral 24B on Compact Keys", 15.5, C["red"], weight="800")
    text(d, 1052, 282, "Scored 0/100 on valid extracted", 14, C["ink"], weight="600")
    text(d, 1052, 304, "telemetry & netpol keys", 14, C["muted"])
    text(d, 1052, 330, "M3: 58.1% (50/86) @ 5.00% FPR", 13, C["red"], weight="700")

    d.add(f'<rect x="900" y="368" width="305" height="135" rx="10" fill="#fff" stroke="{C["green"]}" stroke-width="2.5"/>')
    text(d, 1052, 398, "Gemma 12B & Hybrid M4", 15.5, C["green"], weight="800")
    text(d, 1052, 426, "Gemma M3 <=5% pooled: 82.6%", 14, C["ink"], weight="700")
    text(d, 1052, 450, "(nom. 5%: 83.7% @ 7.22% FPR)", 13, C["muted"], weight="600")
    pill(d, 1052, 484, "M4 Fam I: 41/41 (100.0%)", C["blue2"], size=12.5)
    d.add("</g>")

    p1 = "M 415 355 L 480 355"
    p2 = "M 810 355 L 875 355"
    arrow(d, p1, C["sky"], "arrw")
    arrow(d, p2, C["orange"], "arr")
    mover(d, p1, 2.2, 1.0, C["sky"], label="regex")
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
