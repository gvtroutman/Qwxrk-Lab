"""Cross-platform bootstrap for the desktop lab. No project data is needed for setup."""
from pathlib import Path
import json
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
ENV = ROOT / ".venv"
PYTHON = ENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
PIP = "26.3.1"
REQUIREMENTS = ROOT / "requirements.txt"
CHECK = """
import sys
from importlib.metadata import version, PackageNotFoundError
from pathlib import Path
if sys.prefix == sys.base_prefix or Path(sys.prefix).resolve() != Path('.venv').resolve():
    sys.exit('Expected an isolated .venv in this folder.')
if sys.version_info[:2] != (3,12) or sys.maxsize < 2**32:
    sys.exit('The existing environment needs 64-bit Python 3.12.')
if len(sys.argv) > 1:
    for spec in sys.argv[1:]:
        name, wanted = spec.split('==')
        try:
            actual = version(name)
        except PackageNotFoundError:
            actual = 'missing'
        if actual != wanted:
            print(name, actual, 'requires', wanted)
            sys.exit(2)
"""


def call(*args, check=True):
    return subprocess.run([str(PYTHON), *args], cwd=ROOT, check=check).returncode


def setup(doctor=False, repair=False):
    if not REQUIREMENTS.is_file() or not (ROOT/"field.py").is_file():
        raise ValueError("Extract the full desktop ZIP before running setup.")
    if not PYTHON.is_file():
        if doctor:
            raise ValueError("No local environment. Run the launcher with --verify to install and test.")
        if sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32:
            raise ValueError("Install 64-bit Python 3.12 and run the launcher with that interpreter.")
        if ENV.exists():
            raise ValueError("Incomplete .venv. Use a fresh extraction and retain the old folder for recovery.")
        print("Preparing a local Python environment...", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(ENV)], check=True)
    call("-I", "-c", CHECK)
    pins = [s.strip() for s in REQUIREMENTS.read_text().splitlines() if s.strip() and not s.startswith("#")]
    specs = ["pip=="+PIP, *pins]
    status = call("-I", "-c", CHECK, *specs, check=False)
    if doctor and status:
        raise ValueError("Core versions differ. Run --verify to synchronize this environment.")
    if repair or status == 2:
        print("Installing pinned packages from wheels. Internet access may be needed.", flush=True)
        install = ["-I","-m","pip","install","--disable-pip-version-check","--only-binary=:all:"]
        call(*install, specs[0])
        if repair:
            install.append("--force-reinstall")
        call(*install, "-r", str(REQUIREMENTS))
        call("-I", "-c", CHECK, *specs)
    elif status:
        raise ValueError("Cannot inspect this Python environment. Try a fresh extraction.")
    call("-I", "-m", "pip", "check")


def main(args):
    if "--help" in args or "-h" in args:
        print("Use --doctor to inspect setup, --verify to install and test, or --repair to reinstall and test.")
        print("With no setup option the lab starts. Dashboard options include --port, --workers and --data.")
        print("With the lab stopped: --backup DATA NEW_BACKUP or --restore BACKUP NEW_DATA")
        print("From a fresh installation: --upgrade OLD_DATA NEW_BACKUP")
        print("Use --report for a local JSON setup summary without project contents.")
        return 0
    if args == ["--report"]:
        from beta_check import VERSION
        info = dict(version=VERSION, system=platform.system(), machine=platform.machine(),
                    launcher=platform.python_version(), environment=PYTHON.is_file(),
                    status="missing", nextStep="--verify")
        if PYTHON.is_file():
            try:
                # Do not include pip output, paths, machine names or user data.
                result = subprocess.run([str(PYTHON), "-I", str(ROOT/"launch.py"), "--doctor"],
                                        cwd=ROOT, capture_output=True, timeout=60)
                info.update(status="repair" if result.returncode else "ready",
                            nextStep="--repair" if result.returncode else "--verify")
            except (OSError, subprocess.TimeoutExpired):
                info.update(status="unavailable", nextStep="fresh extraction")
        print(json.dumps(info))
        return 0 if info["status"] == "ready" else 1
    if args and args[0] == "--upgrade":
        if len(args) != 3 or any(s.startswith("--") for s in args[1:]):
            print("Stop the old lab. Specify OLD_DATA and a new private backup path.", file=sys.stderr)
            return 2
        old, backup = map(Path, args[1:])
        dest = ROOT/"data"
        if (dest.exists() or dest.is_symlink() or backup.exists() or backup.is_symlink()
                or not old.is_dir() or ROOT.resolve().is_relative_to(old.resolve())
                or backup.resolve().is_relative_to(ROOT.resolve())
                or backup.resolve().is_relative_to(old.resolve())):
            print("Use an existing data folder, a fresh lab and a new backup outside both.", file=sys.stderr)
            return 1
        if main(["--verify"]) or main(["--backup", str(old), str(backup)]):
            return 1
        if main(["--restore", str(backup), str(dest)]):
            print("Keep the verified backup. Restore into a fresh folder.", file=sys.stderr)
            return 1
        print("Upgrade copy ready. Check a known notebook before retiring the old installation.")
        return 0
    if args and args[0] in ("--backup", "--restore"):
        if len(args) != 3 or any(s.startswith("--") for s in args[1:]):
            print("Specify the source and a new destination. Stop the lab first.", file=sys.stderr)
            return 2
        try:
            from lab_backup import snapshot
            count = snapshot(args[1], args[2], restore=args[0] == "--restore")
            print(f"Verified {count} files. Keep this copy private.")
            return 0
        except (ValueError, OSError) as exc:
            print("Copy stopped.", exc, file=sys.stderr)
            return 1
    modes = {"--verify","--repair","--doctor"}
    if {"--report","--upgrade"}.intersection(args) or (modes.intersection(args) and len(args) != 1):
        print("Choose one setup option without dashboard arguments.", file=sys.stderr)
        return 2
    try:
        setup("--doctor" in args, "--repair" in args)
        if "--doctor" in args:
            print("Core versions and dependencies match. Default local data folder:",
                  "present" if (ROOT/"data").is_dir() else "absent")
            print("No project contents inspected. Use --verify to run bundled checks.")
            return 0
        if modes.intersection(args):
            call("beta_check.py")
            call("conjectures.py", "voxel-evidence.json", "--verify")
            print("Verified sample replays and geometry evidence. The dashboard was not started.")
            return 0
        return call("field.py", *args, check=False)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        detail = f"Command failed (exit {exc.returncode})." if isinstance(exc, subprocess.CalledProcessError) else str(exc)
        print("Setup stopped.", detail, file=sys.stderr)
        print("Check Python 3.12, write access, free space and package connectivity. Try --repair for broken dependencies.", file=sys.stderr)
        print("If the environment is incomplete, extract into a new folder. Keep the old data directory.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
