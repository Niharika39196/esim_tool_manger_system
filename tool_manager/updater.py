import subprocess
import shutil
import platform
import re

TOOLS = {
    "ngspice": {
        "name": "Ngspice",
        "check_command": "ngspice",
        "version_command": ["ngspice", "--version"],
        "version_pattern": r"ngspice-(\d+)",
        "winget_id": "KiCad.KiCad",
        "choco_id": "ngspice",
        "linux_package": "ngspice",
        "latest_version_url": "https://sourceforge.net/projects/ngspice/files/ng-spice-rework/"
    },
    "kicad": {
        "name": "KiCad",
        "check_command": "kicad",
        "version_command": ["kicad", "--version"],
        "version_pattern": r"(\d+\.\d+\.\d+)",
        "winget_id": "KiCad.KiCad",
        "choco_id": "kicad",
        "linux_package": "kicad",
    },
    "python": {
        "name": "Python",
        "check_command": "python",
        "version_command": ["python", "--version"],
        "version_pattern": r"Python (\d+\.\d+\.\d+)",
        "winget_id": "Python.Python.3",
        "choco_id": "python",
        "linux_package": "python3",
    },
    "git": {
        "name": "Git",
        "check_command": "git",
        "version_command": ["git", "--version"],
        "version_pattern": r"git version (\d+\.\d+\.\d+)",
        "winget_id": "Git.Git",
        "choco_id": "git",
        "linux_package": "git",
    }
}


def is_tool_installed(tool_key):
    """Check if a tool is installed."""
    return shutil.which(TOOLS[tool_key]["check_command"]) is not None


def get_installed_version(tool_key):
    """Get the currently installed version of a tool."""
    tool = TOOLS[tool_key]
    try:
        result = subprocess.run(
            tool["version_command"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        output = result.stdout + result.stderr
        match = re.search(tool["version_pattern"], output)
        if match:
            return match.group(1)
        return "unknown"
    except FileNotFoundError:
        return None
    except Exception as e:
        return None


def update_via_winget(tool_key):
    """Update a tool using winget."""
    tool = TOOLS[tool_key]
    winget_id = tool.get("winget_id")
    if not winget_id or not shutil.which("winget"):
        return False
    print(f"  Trying winget upgrade...")
    try:
        subprocess.run(
            ["winget", "upgrade", "--id", winget_id,
             "--silent", "--accept-package-agreements",
             "--accept-source-agreements"],
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        print("  winget upgrade failed.")
        return False


def update_via_choco(tool_key):
    """Update a tool using Chocolatey."""
    tool = TOOLS[tool_key]
    choco_id = tool.get("choco_id")
    if not choco_id or not shutil.which("choco"):
        return False
    print(f"  Trying Chocolatey upgrade...")
    try:
        subprocess.run(
            ["choco", "upgrade", choco_id, "-y"],
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        print("  Chocolatey upgrade failed.")
        return False


def update_via_apt(tool_key):
    """Update a tool on Linux using apt-get."""
    tool = TOOLS[tool_key]
    print(f"  Trying apt-get upgrade...")
    try:
        subprocess.run(["sudo", "apt-get", "update"], check=True)
        subprocess.run(
            ["sudo", "apt-get", "install", "--only-upgrade",
             "-y", tool["linux_package"]],
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        print("  apt-get upgrade failed.")
        return False


def update_tool(tool_key):
    """Update a single tool to its latest version."""
    if tool_key not in TOOLS:
        print(f"  Unknown tool: '{tool_key}'")
        return False

    tool = TOOLS[tool_key]
    print(f"\n--- Updating {tool['name']} ---")

    if not is_tool_installed(tool_key):
        print(f"  {tool['name']} is not installed. Please install it first.")
        return False

    current_version = get_installed_version(tool_key)
    if current_version:
        print(f"  Current version: {current_version}")
    else:
        print(f"  Could not detect current version.")

    os_name = platform.system()
    success = False

    if os_name == "Windows":
        success = update_via_winget(tool_key)
        if not success:
            success = update_via_choco(tool_key)
    elif os_name == "Linux":
        success = update_via_apt(tool_key)
    else:
        print(f"  Unsupported OS: {os_name}")
        return False

    if success:
        new_version = get_installed_version(tool_key)
        if new_version and new_version != current_version:
            print(f"  Updated: {current_version} → {new_version}")
        else:
            print(f"  Already at latest version: {current_version}")
    else:
        print(f"  Could not auto-update {tool['name']}.")
        print(f"  Please update manually from the official website.")

    return success


def check_versions():
    """Just print current versions of all tools without updating."""
    print("\n========================================")
    print("  eSim Tool Manager — Version Check")
    print("========================================")
    for tool_key in TOOLS:
        tool = TOOLS[tool_key]
        if is_tool_installed(tool_key):
            version = get_installed_version(tool_key)
            print(f"  {tool['name']}: v{version}")
        else:
            print(f"  {tool['name']}: NOT INSTALLED")


def update_all_tools():
    """Update all installed tools."""
    print("\n========================================")
    print("  eSim Tool Manager — Update All Tools")
    print("========================================")

    results = {}
    for tool_key in TOOLS:
        if is_tool_installed(tool_key):
            results[tool_key] = update_tool(tool_key)
        else:
            print(f"\n--- {TOOLS[tool_key]['name']} ---")
            print(f"  Not installed. Skipping update.")
            results[tool_key] = False

    print("\n========================================")
    print("  Update Summary")
    print("========================================")
    for tool_key, success in results.items():
        if not is_tool_installed(tool_key):
            status = "NOT INSTALLED"
            icon = "-"
        elif success:
            status = "UP TO DATE"
            icon = "+"
        else:
            status = "UPDATE FAILED"
            icon = "x"
        print(f"  [{icon}] {TOOLS[tool_key]['name']}: {status}")

    return results


if __name__ == "__main__":
    check_versions()
    update_all_tools()