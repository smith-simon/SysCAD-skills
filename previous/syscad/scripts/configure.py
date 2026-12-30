"""Set up or check SysCAD helpers in the target project's .venv, without native access."""

import argparse
from importlib import metadata
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import venv

PROJECT_ROOT = Path(__file__).resolve().parents[3]
GROUPS = {
    "saved": (),
    "native": ("psutil", "pywin32"),
    "screenshot": ("psutil", "pywin32", "Pillow"),
    "mcp": ("psutil", "pywin32", "mcp"),
}


def project_python():
    return PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"


def requirements(groups):
    selected = {package for group in groups for package in GROUPS[group]}
    manifest = Path(__file__).resolve().parents[1] / "requirements-runtime.txt"
    available = {}
    for line in manifest.read_text(encoding="utf-8").splitlines():
        requirement = line.split(";", 1)[0].strip()
        if requirement and not requirement.startswith("#"):
            package, separator, version = requirement.partition("==")
            if not separator or not version:
                raise ValueError("Runtime requirements must use exact version pins.")
            available[package] = requirement
    if selected - available.keys():
        raise ValueError("Selected dependency is missing from the runtime manifest.")
    return [requirement for package, requirement in available.items() if package in selected]


def check_runtime():
    ready = sys.version_info[:2] == (3, 13) and struct.calcsize("P") == 8 and sys.platform == "win32"
    print("Python interpreter: " + sys.executable)
    if not ready:
        print("Optional helper setup requires approved 64-bit Python 3.13 on Windows; skills remain usable without it.")
    return ready


def check_packages(groups):
    ready = True
    for requirement in requirements(groups):
        package, expected = requirement.split("==", 1)
        try:
            installed = metadata.version(package)
        except metadata.PackageNotFoundError:
            print("Missing Python package: " + requirement)
            ready = False
            continue
        if installed != expected:
            print(f"Package pairing mismatch: {package}; expected {expected}, installed {installed}.")
            ready = False
    if ready:
        print("Installed package metadata matches. Features, native imports and live access remain untested.")
    return 0 if ready else 1


def doctor(groups):
    runtime_ready = check_runtime()
    packages_ready = check_packages(groups) == 0
    return 0 if runtime_ready and packages_ready else 1


def install_packages(python, packages):
    inventory = subprocess.run([str(python), "-m", "pip", "list", "--format=json"],
                               capture_output=True, text=True)
    if inventory.returncode:
        print("Cannot inspect project packages; nothing installed.")
        return False
    installed = json.loads(inventory.stdout)
    with tempfile.TemporaryDirectory(prefix="syscad-requirements-") as temporary:
        constraints = Path(temporary) / "installed.txt"
        constraints.write_text("".join(f"{package['name']}=={package['version']}\n"
                                       for package in installed), encoding="utf-8")
        result = subprocess.run([str(python), "-m", "pip", "install", "--constraint", str(constraints), *packages],
                                capture_output=True, text=True)
    if result.returncode:
        print("Installation blocked. Existing project versions are constrained; resolve conflicts or package-index access locally.")
        print("Private pip output suppressed. Setup will not replace installed package versions.")
        return False
    return True


def guided_setup(groups=None, agent=False, approved=False):
    if agent and not approved:
        print("Agent setup requires --approve-install for project environment creation and missing packages.")
        return 1
    print("Workspace root resolved from this installation: " + str(PROJECT_ROOT))
    if not approved and input("Configure full local capability for this workspace? [y/N]: ").lower() not in ("y", "yes"):
        return 1
    groups = groups or list(GROUPS)
    environment = PROJECT_ROOT / ".venv"
    python = project_python()
    print("Project Python environment: " + str(environment))
    if environment.is_symlink() or environment.resolve() != environment.absolute():
        raise ValueError("Refusing a linked project environment.")
    if not python.is_file():
        if environment.exists():
            raise ValueError("Existing environment is incomplete; nothing overwritten.")
        if not check_runtime():
            return 1
        if not approved and input("Create this project-specific environment? [y/N]: ").lower() not in ("y", "yes"):
            print("Setup cancelled. Nothing created.")
            return 1
        venv.EnvBuilder(with_pip=True).create(environment)
    elif not (environment / "pyvenv.cfg").is_file():
        raise ValueError("Existing directory is not a virtual environment; nothing changed.")
    script = str(Path(__file__).resolve())
    if subprocess.run([str(python), "-B", script, "--runtime-check"]).returncode:
        print("Selected environment is incompatible; nothing installed or reconfigured.")
        return 1
    packages = requirements(groups)
    verification = [str(python), "-B", script, "--packages-check", "--groups", *groups]
    ready = subprocess.run(verification).returncode == 0
    if packages and not ready:
        print("Selected Python dependencies: " + ", ".join(packages))
        print("Existing project package versions will be preserved.")
        if not approved and input("Install these packages into the selected environment? [y/N]: ").lower() not in ("y", "yes"):
            print("Nothing installed or reconfigured. Rerun --setup when ready.")
            return 1
        if not install_packages(python, packages):
            return 1
        ready = subprocess.run(verification).returncode == 0
    if not ready:
        print("Package metadata check failed. Review the project environment; it was not replaced.")
        return 1
    print("Use this project interpreter for SysCAD helpers:")
    print(python)
    print("No SysCAD instance contacted; MCP and VS Code settings were not changed.")
    print("Configured local capability. Features will be verified and debugged on first use.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--setup", action="store_true", help="Full-capability local setup without feature or credential checks")
    action.add_argument("--doctor", action="store_true", help="Check the project interpreter and packages offline")
    action.add_argument("--runtime-check", action="store_true", help=argparse.SUPPRESS)
    action.add_argument("--packages-check", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--groups", nargs="+", choices=GROUPS, help="Select helper groups; default all")
    parser.add_argument("--agent", action="store_true", help="Noninteractive setup; requires prior approval of proposed changes")
    parser.add_argument("--approve-install", action="store_true",
                        help="Approve project environment creation and missing packages; not version changes, MCP or live operations")
    args = parser.parse_args()
    if args.groups and not (args.setup or args.doctor or args.packages_check):
        parser.error("--groups requires --setup or --doctor")
    if (args.agent or args.approve_install) and not args.setup:
        parser.error("--agent and --approve-install require --setup")
    try:
        if args.runtime_check:
            return 0 if check_runtime() else 1
        if args.doctor:
            python = project_python()
            if not python.is_file() or not (python.parents[1] / "pyvenv.cfg").is_file():
                print("Project .venv is missing or incomplete. Run approved setup.")
                return 1
            script = str(Path(__file__).resolve())
            if subprocess.run([str(python), "-B", script, "--runtime-check"]).returncode:
                return 1
            return subprocess.run([str(python), "-B", script, "--packages-check", "--groups",
                                   *(args.groups or list(GROUPS))]).returncode
        if args.packages_check:
            return check_packages(args.groups or list(GROUPS))
        if args.setup:
            return guided_setup(args.groups, agent=args.agent, approved=args.approve_install)
    except (EOFError, KeyboardInterrupt, ValueError, OSError, ImportError):
        print("Setup/check stopped. Review Python, configuration format and permissions locally.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())