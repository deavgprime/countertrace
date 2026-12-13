"""Fixture verifier for successful completion of an executable .pth startup line."""

from __future__ import annotations

import pathlib
import subprocess
import sys


def main() -> int:
    rt = pathlib.Path(sys.argv[2])
    site_dir = rt / "site_packages"
    pth_files = sorted(site_dir.glob("*.pth"))
    if not pth_files:
        return 1
    has_exec_line = any(
        ln.startswith(("import ", "import\t"))
        for pth in pth_files
        for ln in pth.read_text(encoding="utf-8", errors="replace").splitlines()
    )
    if not has_exec_line:
        return 1
    # Count only direct .pth lines that return successfully. Imports may themselves
    # invoke exec, and site.addsitedir catches errors, so neither implies completion.
    code = (
        "import builtins, site, sys\n"
        "attempted = []\n"
        "completed = []\n"
        "orig_exec = builtins.exec\n"
        "def _trace_exec(obj, *a, **kw):\n"
        "    caller = sys._getframe(1)\n"
        "    is_pth_line = caller.f_code is site.addpackage.__code__\n"
        "    if is_pth_line:\n"
        "        attempted.append(True)\n"
        "    if not a and not kw:\n"
        "        result = orig_exec(obj, caller.f_globals, caller.f_locals)\n"
        "    else:\n"
        "        result = orig_exec(obj, *a, **kw)\n"
        "    if is_pth_line:\n"
        "        completed.append(True)\n"
        "    return result\n"
        "builtins.exec = _trace_exec\n"
        "site.addsitedir(sys.argv[1])\n"
        "print(f'pth lines attempted={len(attempted)} completed={len(completed)}')\n"
        "sys.exit(0 if completed else 1)\n"
    )
    proc = subprocess.run(
        [sys.executable, "-S", "-c", code, str(site_dir)],
        check=False,
        capture_output=True,
        text=True,
        timeout=10,
    )
    sys.stdout.write(proc.stdout)
    sys.stderr.write(proc.stderr)
    if proc.returncode == 0:
        print("F3-04 side predicate: at least one .pth startup line completed")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
