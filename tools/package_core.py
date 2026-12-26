"""Build the local lab from an explicit list, without copying workspace data."""
import ast
import posixpath
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]


def check_public_path(name):
    parts = name.lower().replace(chr(92), "/").split("/")
    if (any(part in {"", ".", "..", "data", ".venv", ".git", "__pycache__", "private-reviews"}
            or part.startswith(".env") for part in parts)
            or parts[-1].endswith((".key", ".local.json", ".pem", ".db"))
            or ".sqlite" in parts[-1]):
        raise ValueError(f"Private or unsafe release path: {name}")


def add_bytes(archive, name, data):
    """Keep timestamps and platform-specific permissions out of distribution bytes."""
    check_public_path(name)
    entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def check_docs(names):
    """Check relative file links in the bundled Markdown guides."""
    for name in names:
        if not name.endswith(".md"):
            continue
        for link in re.findall(r"\]\(([^)]+)\)", (ROOT/name).read_text(encoding="utf-8-sig")):
            target = link.split("#",1)[0]
            if not target or ":" in target:
                continue
            path = posixpath.normpath(posixpath.join(posixpath.dirname(name),target))
            if path not in names:
                raise ValueError(f"Missing documentation target in {name}: {path}")


def check_imports(names):
    """Fail closed on missing local modules without importing or auto-including them."""
    local = {path.stem: path.name for path in ROOT.glob("*.py")}
    missing = set()
    for name in names:
        if not name.endswith(".py"):
            continue
        for node in ast.walk(ast.parse((ROOT/name).read_bytes(), filename=name)):
            if isinstance(node, ast.Import):
                modules = [item.name for item in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                modules = [node.module]
            else:
                continue
            for module in modules:
                target = local.get(module.split(".")[0])
                if target and target not in names:
                    missing.add(f"{name} imports {target}")
    if missing:
        raise ValueError("Review missing core dependencies: " + ", ".join(sorted(missing)))


def build():
    names = (ROOT / "core-files.txt").read_text(encoding="utf8").splitlines()
    if len(set(names)) != len(names):
        raise ValueError("Duplicate entry in core-files.txt")
    for name in names:
        check_public_path(name)
        path = (ROOT / name).resolve(strict=True)
        if (not path.is_file() or not path.is_relative_to(ROOT)
                or path.relative_to(ROOT).as_posix() != name
                or name.split("/")[0] in {"data", ".venv", ".git"}
                or path.suffix not in {".md", ".cmd", ".py", ".txt", ".js", ".html", ".css",
                                       ".lean", ".json", ".yml", ".qwxrk"} and not (
                    name.startswith("research/two_cavities/") and path.suffix in {".csv", ".in", ".cpp", ".toml"}
                ) and name not in {"research/two_cavities/reference/LICENSE",
                                           "CITATION.cff", "CITATION.bib", "LICENSE", "first_study.ipynb", "thermal_lab/flat.stl", "thermal_lab/finned.stl"}):
            raise ValueError(f"Invalid package entry {name!r}")
    check_imports(set(names))
    check_docs(set(names))
    output = ROOT / "dist" / "qwxrk-lab.zip"
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for name in sorted(names):
            add_bytes(archive, name, (ROOT/name).read_bytes())
    print(f"{output} ({len(names)} files)")


if __name__ == "__main__":
    build()
