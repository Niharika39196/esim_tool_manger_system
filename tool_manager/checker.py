import subprocess
import shutil
import platform
import sys
import re

DEPENDENCIES = {
    "python": {
        "name": "Python 3",
        "check_command": "python",
        "version_command": ["python", "--version"],
        "version_pattern": r"Python (\d+\.\d+\.\d+)",
        "minimum_version": "3.6.0",
        "required_for": "eSim core scripting",
        "install_hint": "https://www.python.org/downloads/"
    },
    "pip": {
        "name": "pip",
        "check_command": "pip",
        "version_command": ["python", "-m", "pip", "--version"],
        "version_pattern": r"pip (\d+\.\d+)",
        "minimum_version": "20.0",
        "required_for": "Installing Python packages",
        "install_hint": "Run: python -m ensurepip --upgrade"
    },
    "git": {
        "name": "Git",
        "check_command": "git",
        "version_command": ["git", "--version"],
        "version_pattern": r"git version (\d+\.\d+\.\d+)",
        "minimum_version": "2.0.0",
        "required_for": "Version control",
        "install_hint": "https://git-scm.com/downloads"
    },
    "ngspice": {
        "name": "Ngspice",
        "check_command": "ngspice",
        "version_command": ["ngspice", "--version"],
        "version_pattern": r"ngspice-(\d+)",
        "minimum_version": "40",
        "required_for": "Circuit simulation in eSim",
        "install_hint": "Run: python main.py install ngspice"
    },
    "kicad": {
        "name": "KiCad",
        "check_command": "kicad",
        "version_command": ["kicad", "--version"],
        "version_pattern": r"(\d+\.\d+\.\d+)",
        "minimum_version": "7.0.0",
        "required_for": "PCB design in eSim",
        "install_hint": "Run: python main.py install kicad"
    }
}

PYTHON_PACKAGES = {
    "PySpice": {
        "name": "PySpice",
        "import_name": "PySpice",
        "required_for": "Python interface to ngspice",
        "install_hint": "Run: pip install PySpice"
    },
    "numpy": {
        "name": "NumPy",
        "import_name": "numpy",
        "required_for": "Numerical computations in eSim",
        "install_hint": "Run: pip install numpy"
    },
    "matplotlib": {
        "name": "Matplotlib",
        "import_name": "matplotlib",
        "required_for": "Plotting simulation results",
        "install_hint": "Run: pip install matplotlib"
    }
}


def parse_version(version_str):
    """Convert a version string like '3.9.1' into a tuple (3, 9, 1)."""
    try:
        parts = re.findall(r"\d+", version_str)
        return tuple(int(x) for x in parts[:3])
    except Exception:
        return (0,)


def get_version(dep_key):
    """Get installed version of a system tool."""
    dep = DEPENDENCIES[dep_key]
    try:
        result = subprocess.run(
            dep["version_command"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        output = result.stdout + result.stderr
        match = re.search(dep["version_pattern"], output)
        if match:
            return match.group(1)
        return "unknown"
    except FileNotFoundError:
        return None
    except Exception:
        return None


def check_version_meets_minimum(installed, minimum):
    """Return True if installed version >= minimum version."""
    try:
        return parse_version(installed) >= parse_version(minimum)
    except Exception:
        return False


def check_python_package(pkg_key):
    """Check if a Python package is importable."""
    pkg = PYTHON_PACKAGES[pkg_key]
    try:
        __import__(pkg["import_name"])
        return True
    except ImportError:
        return False


def check_all_dependencies():
    """Check all system tools and Python packages."""

    print("\n========================================")
    print("  eSim Tool Manager — Dependency Check")
    print("========================================")

    all_ok = True
    missing = []
    warnings = []

    # --- System tools ---
    print("\n  System Tools:")
    print("  " + "-" * 38)

    for dep_key, dep in DEPENDENCIES.items():
        installed = shutil.which(dep["check_command"]) is not None

        if not installed:
            version = None
        else:
            version = get_version(dep_key)

        if not installed:
            status = "MISSING"
            icon = "x"
            all_ok = False
            missing.append(dep)
        elif version == "unknown" or version is None:
            status = "INSTALLED (version unknown)"
            icon = "+"
        else:
            min_ver = dep.get("minimum_version", "0")
            meets_min = check_version_meets_minimum(version, min_ver)
            if meets_min:
                status = f"OK  (v{version})"
                icon = "+"
            else:
                status = f"OLD (v{version}, need v{min_ver}+)"
                icon = "!"
                all_ok = False
                warnings.append(dep)

        print(f"  [{icon}] {dep['name']:<12} {status}")

    # --- Python packages ---
    print("\n  Python Packages:")
    print("  " + "-" * 38)

    for pkg_key, pkg in PYTHON_PACKAGES.items():
        installed = check_python_package(pkg_key)
        if installed:
            print(f"  [+] {pkg['name']:<12} OK")
        else:
            print(f"  [x] {pkg['name']:<12} MISSING")
            all_ok = False
            missing.append(pkg)

    # --- Summary ---
    print("\n========================================")
    print("  Summary")
    print("========================================")

    if all_ok:
        print("  All dependencies satisfied!")
        print("  eSim environment is ready.")
    else:
        print(f"  {len(missing)} issue(s) found:\n")
        for item in missing:
            print(f"  - {item['name']}")
            print(f"    Required for: {item['required_for']}")
            print(f"    Fix: {item['install_hint']}\n")

    return all_ok, missing


def install_missing_python_packages():
    """Auto-install any missing Python packages using pip."""
    print("\n  Auto-installing missing Python packages...")
    for pkg_key, pkg in PYTHON_PACKAGES.items():
        if not check_python_package(pkg_key):
            print(f"\n  Installing {pkg['name']}...")
            try:
                subprocess.run(
                    [sys.executable, "-m", "pip", "install", pkg["import_name"]],
                    check=True
                )
                print(f"  {pkg['name']} installed successfully!")
            except subprocess.CalledProcessError:
                print(f"  Failed to install {pkg['name']}.")
                print(f"  Try manually: {pkg['install_hint']}")


if __name__ == "__main__":
    ok, missing = check_all_dependencies()
    if not ok:
        answer = input("\n  Auto-install missing Python packages? (y/n): ")
        if answer.lower() == "y":
            install_missing_python_packages()
            print("\n  Re-checking after installation...")
            check_all_dependencies()