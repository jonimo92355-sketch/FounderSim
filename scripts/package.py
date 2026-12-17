"""Create deterministic zip bundles from committed files only. No network access."""
from hashlib import sha256
from pathlib import Path
from subprocess import check_output
from sys import argv
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return check_output(["git", *args], cwd=ROOT)


def package(dest):
    dest.mkdir(parents=True, exist_ok=True)
    commit = git("rev-parse", "HEAD").decode().strip()
    paths = git("ls-tree", "-r", "--name-only", "-z", commit).decode().strip("\0").split("\0")
    files = {p: git("show", f"{commit}:{p}") for p in paths}
    skill = {p: data for p, data in files.items() if p.startswith(
        ("references/", "templates/", "scenarios/", "schemas/")) or p in {
            "SKILL.md", "PROMPT.md", "LICENSE", "scripts/engine.py", "scripts/play.py",
            "scripts/common.py", "scripts/operations.py", "scripts/report.py"}}
    artifacts = []
    for name, prefix, members in (("FounderSim-v0.2.zip", "FounderSim", files),
                                  ("foundersim-skill-v0.2.zip", "foundersim", skill)):
        path = dest / name
        with ZipFile(path, "w") as z:
            for filename, data in members.items():
                info = ZipInfo(f"{prefix}/{filename}")
                info.external_attr = 0o100644 << 16
                z.writestr(info, data, compress_type=ZIP_DEFLATED)
        artifacts.append(path)
    listing = dest / "MANIFEST.txt"
    listing.write_text(f"FounderSim v0.2 · {commit}\nSource: {len(files)}  Skill: {len(skill)}\n"
                       + "S = also included in the standalone Skill archive\n\n"
                       + "".join(f"{'S' if p in skill else ' '}  {p}\n" for p in files),
                       encoding="utf8")
    artifacts.append(listing)
    for name in ("PROMPT.md", "README.zh-CN.md", "docs/QA.md"):
        output = dest / Path(name).name
        output.write_bytes(files[name])
        artifacts.append(output)
    hashes = "".join(f"{sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in artifacts)
    (dest / "SHA256SUMS").write_text(hashes, encoding="utf8")
    print(hashes)


if __name__ == "__main__":
    if len(argv) != 2:
        raise SystemExit("python3 scripts/package.py OUTPUT_DIR")
    package(Path(argv[1]))
