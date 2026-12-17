"""Build one source and Agent Skills distribution from the reviewed commit."""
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
    required = {"LICENSE", "SKILL.md", "PROMPT.md", "README.md", "README.zh-CN.md",
                ".gitignore", ".github/workflows/test.yml", "scripts/play.py"}
    missing = required.difference(files)
    if missing:
        raise ValueError(f"Missing release files: {sorted(missing)}")
    if any(p.startswith(("saves/",".env","work/")) or p.endswith((".save.json",".gguf",".lock"))
           for p in files):
        raise ValueError("Private or generated file in release tree")
    path = dest / "FounderSim.zip"
    with ZipFile(path, "w") as z:
        for filename, data in files.items():
            info = ZipInfo(f"foundersim/{filename}")
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=ZIP_DEFLATED)
    with ZipFile(path) as z:
        if z.testzip() or any(z.read(f"foundersim/{k}") != v for k,v in files.items()):
            raise ValueError("Archive check failed")
    listing = dest / "MANIFEST.txt"
    listing.write_text(f"FounderSim · {commit}\nTracked files: {len(files)}\n\n"
                       + "\n".join(files) + "\n", encoding="utf8")
    hashes = "".join(f"{sha256(f.read_bytes()).hexdigest()}  {f.name}\n" for f in (path,listing))
    (dest / "SHA256SUMS").write_text(hashes, encoding="utf8")
    print(hashes)


if __name__ == "__main__":
    if len(argv) != 2:
        raise SystemExit("python3 scripts/package.py OUTPUT_DIR")
    package(Path(argv[1]))
