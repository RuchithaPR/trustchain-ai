"""Runs every TrustChain test suite and prints one summary.
ALL EVIDENCE IS SIMULATED."""
import re
import subprocess
import sys

SUITES = ["tests.test_evidence", "tests.test_day3", "tests.test_day4",
          "tests.test_day5", "tests.test_day6"]

total = 0
failed = []
for suite in SUITES:
    r = subprocess.run([sys.executable, "-m", suite], capture_output=True, text=True)
    m = re.search(r"(\d+) of (\d+) tests passed", r.stdout)
    if r.returncode == 0 and m and m.group(1) == m.group(2):
        total += int(m.group(1))
        print(f"OK    {suite:22s} {m.group(1)} of {m.group(2)} passed")
    else:
        failed.append(suite)
        print(f"FAIL  {suite}")
        print((r.stdout + r.stderr)[-1500:])

print()
print(f"{total} tests passed" + (f", FAILED: {', '.join(failed)}" if failed else ", no failures"))
sys.exit(1 if failed else 0)