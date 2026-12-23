"""Download the four public files of the publisher's deposit at one fixed revision and check their sha256.
Usage: python3 00_fetch.py <inputs folder> [monthly]. With "monthly" it also filters the 1.9 GB monthly file while it downloads (nothing large is
kept on disk). The OEWS file is fetched by hand (README, section Data)."""
import hashlib, pathlib, sys, urllib.request

BASE = "https://huggingface.co/datasets/Anthropic/EconomicIndex/resolve/f2c8dc763ffb71835f6d1a05b76cd4e67351c2a9/"
FILES = {
    "aei/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv": ("release_2026_01_15/data/intermediate/aei_raw_claude_ai_2025-11-13_to_2025-11-20.csv", "70dc16780061b84d3f34ddf7fe5c978d65c99a5ef58afd78f9315f886a6a5873"),
    "timeshare/robot_exposure_tasks.csv": ("robot_exposure/robot_exposure_tasks.csv", "28b17551a913fd0d0bad1deb0d1c83584d9a936270e6e545eefb3a8aee081586"),
    "onet/onet_task_statements_20_1.csv": ("release_2025_09_15/data/intermediate/onet_task_statements.csv", "88427f8d2a9f37a7c08b5420c6c66a01cdae6467b716bbbd31989128504b8ebb"),
    "onet/task_matches.csv": ("labor_market_impacts/2026_12/task_matches.csv", "7e40e047f7f5539c87893b2c7a9fa7dd731c80339aa7f69d3091211663c6c2b7"),
}
root = pathlib.Path(sys.argv[1])
for local, (remote, sha) in FILES.items():
    p = root / local
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists():
        urllib.request.urlretrieve(BASE + remote, p)
    got = hashlib.sha256(p.read_bytes()).hexdigest()
    print("ok " if got == sha else "DIFFERENT ", local)
    if got != sha:
        sys.exit(1)
if "monthly" in sys.argv[2:]:
    out = root / "monthly/claude_ai_global_2025_autumn.csv"
    out.parent.mkdir(exist_ok=True)
    with urllib.request.urlopen(BASE + "v1.0/claude_ai.csv") as r, open(out, "wb") as w:
        h, n = hashlib.sha256(), 0
        for line in r:
            h.update(line); n += 1
            if n == 1 or (b"GLOBAL" in line and b",onet," in line and line[:7] in (b"2025-09", b"2025-10", b"2025-11")):
                w.write(line)
    print("monthly file:", n - 1, "rows, sha256", h.hexdigest(), "(compare with v1.0/manifest.json)")
