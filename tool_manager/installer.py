import subprocess
import sys
import platform
import shutil
import urllib.request
import os
import zipfile

TOOLS = {
    "ngspice": {
        "name": "Ngspice",
        "check_command": "ngspice",
        "linux_package": "ngspice",
        "description": "Circuit simulator for eSim",
        "windows_methods": ["choco", "manual"],
        "choco_id": "ngspice",
        "manual_url": "https://sourceforge.net/projects/ngspice/files/ng-spice-rework/44.2/ngspice-44.2_64.7z/download",
        "manual_note": "Download from: https://ngspice.sourceforge.io/download.html"
    },
    "kicad": {
        "name": "KiCad",
        "check_command": "kicad",
        "linux_package": "kicad",
        "description": "PCB design tool for eSim",
        "windows_methods": ["choco", "winget", "manual"],
        "choco_id": "kicad",
        "winget_id": "KiCad.KiCad",
        "manual_note": "Download from: https://www.kicad.org/download/windows/"
    },
    "python": {
        "name": "Python",
        "check_command": "python",
        "linux_package": "python3",
        "description": "Required for eSim scripting",
        "windows_methods": ["winget"],
        "winget_id": "Python.Python.3"
    },
    "git": {
        "name": "Git",
        "check_command": "git",
        "linux_package": "git",
        "description": "Version control for eSim projects",
        "windows_methods": ["winget"],
        "winget_id": "Git.Git"
    }
}


def is_tool_installed(tool_key):
    """Check if a tool is already installed by looking it up in PATH."""
    tool = TOOLS[tool_key]
    return shutil.which(tool["check_command"]) is not None


def is_winget_available():
    """Check if winget is available."""
    return shutil.which("winget") is not None


def is_choco_available():
    """Check if Chocolatey is available."""
    return shutil.which("choco") is not None


def install_via_winget(tool_key):
    """Try installing using winget."""
    tool = TOOLS[tool_key]
    if not is_winget_available():
        return False
    winget_id = tool.get("winget_id")
    if not winget_id:
        return False
    print(f"  Trying winget...")
    try:
        subprocess.run(
            ["winget", "install", "--id", winget_id, "--silent",
             "--accept-package-agreements", "--accept-source-agreements"],
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        print(f"  winget failed.")
        return False


def install_via_choco(tool_key):
    """Try installing using Chocolatey."""
    tool = TOOLS[tool_key]
    if not is_choco_available():
        print(f"  Chocolatey not found. Trying to install Chocolatey first...")
        if not install_chocolatey():
            return False
    choco_id = tool.get("choco_id")
    if not choco_id:
        return False
    print(f"  Trying Chocolatey...")
    try:
        subprocess.run(
            ["choco", "install", choco_id, "-y"],
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        print(f"  Chocolatey install failed.")
        return False


def install_chocolatey():
    """Install Chocolatey package manager on Windows."""
    print("  Installing Chocolatey package manager...")
    try:
        ps_command = (
            "Set-ExecutionPolicy Bypass -Scope Process -Force; "
            "[System.Net.ServicePointManager]::SecurityProtocol = "
            "[System.Net.ServicePointManager]::SecurityProtocol -bor 3072; "
            "iex ((New-Object System.Net.WebClient).DownloadString("
            "'https://community.chocolatey.org/install.ps1'))"
        )
        subprocess.run(
            ["powershell", "-Command", ps_command],
            check=True
        )
        print("  Chocolatey installed successfully!")
        return True
    except subprocess.CalledProcessError:
        print("  Failed to install Chocolatey.")
        return False


def show_manual_instructions(tool_key):
    """Show manual download instructions as last resort."""
    tool = TOOLS[tool_key]
    note = tool.get("manual_note")
    if note:
        print(f"\n  Could not auto-install {tool['name']}.")
        print(f"  Please install manually:")
        print(f"  {note}")
        print(f"  After installing, re-run this tool to verify.")


def install_on_windows(tool_key):
    """Try multiple methods to install on Windows."""
    tool = TOOLS[tool_key]
    methods = tool.get("windows_methods", ["winget"])

    for method in methods:
        print(f"\n  Attempting method: {method}")
        if method == "winget":
            if install_via_winget(tool_key):
                return True
        elif method == "choco":
            if install_via_choco(tool_key):
                return True
        elif method == "manual":
            show_manual_instructions(tool_key)
            return False

    return False


def install_on_linux(tool_key):
    """Install a tool on Linux using apt-get."""
    tool = TOOLS[tool_key]
    print(f"  Installing {tool['name']} using apt-get...")
    try:
        subprocess.run(["sudo", "apt-get", "update"], check=True)
        subprocess.run(
            ["sudo", "apt-get", "install", "-y", tool["linux_package"]],
            check=True
        )
        print(f"  {tool['name']} installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  Installation failed: {e}")
        return False


def install_tool(tool_key):
    """Main function to install a single tool."""
    if tool_key not in TOOLS:
        print(f"  Unknown tool: '{tool_key}'")
        print(f"  Available tools: {', '.join(TOOLS.keys())}")
        return False

    tool = TOOLS[tool_key]
    print(f"\n--- {tool['name']} ---")
    print(f"  Description: {tool['description']}")

    if is_tool_installed(tool_key):
        print(f"  Already installed. Skipping.")
        return True

    os_name = platform.system()
    if os_name == "Windows":
        success = install_on_windows(tool_key)
    elif os_name == "Linux":
        success = install_on_linux(tool_key)
    else:
        print(f"  Unsupported OS: {os_name}")
        return False

    if success:
        print(f"  {tool['name']} installed successfully!")
    return success


def install_all_tools():
    """Install all tools and print a summary."""
    print("\n========================================")
    print("  eSim Tool Manager — Install All Tools")
    print("========================================")

    results = {}
    for tool_key in TOOLS:
        results[tool_key] = install_tool(tool_key)

    print("\n========================================")
    print("  Installation Summary")
    print("========================================")
    for tool_key, success in results.items():
        icon = "+" if success else "x"
        status = "OK" if success else "FAILED / MANUAL REQUIRED"
        print(f"  [{icon}] {TOOLS[tool_key]['name']}: {status}")

    passed = sum(results.values())
    total = len(results)
    print(f"\n  {passed}/{total} tools ready.")
    return results


if __name__ == "__main__":
    install_all_tools()