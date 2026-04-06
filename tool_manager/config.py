import os
import sys
import platform
import subprocess
import shutil
import json

CONFIG_FILE = "esim_tools_config.json"

DEFAULT_CONFIG = {
    "tools": {
        "ngspice": {
            "enabled": True,
            "custom_path": "",
            "extra_args": ""
        },
        "kicad": {
            "enabled": True,
            "custom_path": "",
            "extra_args": ""
        }
    },
    "environment": {
        "auto_fix_path": True,
        "backup_path": True
    }
}

WINDOWS_TOOL_PATHS = {
    "ngspice": [
        r"C:\Spice64\bin",
        r"C:\Program Files\ngspice\bin",
        r"C:\ngspice\bin"
    ],
    "kicad": [
        r"C:\Program Files\KiCad\9.0\bin",
        r"C:\Program Files\KiCad\8.0\bin",
        r"C:\Program Files\KiCad\7.0\bin"
    ]
}


def load_config():
    """Load config from JSON file, or create default if not exists."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                config = json.load(f)
            print(f"  Config loaded from {CONFIG_FILE}")
            return config
        except json.JSONDecodeError:
            print(f"  Config file corrupted. Using defaults.")
            return DEFAULT_CONFIG.copy()
    else:
        print(f"  No config found. Creating default config.")
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()


def save_config(config):
    """Save config dictionary to JSON file."""
    try:
        with open(CONFIG_FILE, "w") as f:
            json.dump(config, f, indent=4)
        print(f"  Config saved to {CONFIG_FILE}")
        return True
    except Exception as e:
        print(f"  Failed to save config: {e}")
        return False


def find_tool_path_windows(tool_name):
    """Search common Windows install locations for a tool."""
    possible_paths = WINDOWS_TOOL_PATHS.get(tool_name, [])
    for path in possible_paths:
        exe = os.path.join(path, f"{tool_name}.exe")
        if os.path.exists(exe):
            return path
    return None


def get_current_path():
    """Get the current PATH environment variable."""
    return os.environ.get("PATH", "")


def is_path_in_env(path_to_check):
    """Check if a directory is already in PATH."""
    current_path = get_current_path()
    paths = current_path.split(os.pathsep)
    return any(
        os.path.normcase(p) == os.path.normcase(path_to_check)
        for p in paths
    )


def add_to_path_windows(new_path):
    """Permanently add a directory to Windows PATH using setx."""
    if is_path_in_env(new_path):
        print(f"  Already in PATH: {new_path}")
        return True
    try:
        current = subprocess.run(
            ["reg", "query",
             r"HKCU\Environment",
             "/v", "PATH"],
            capture_output=True, text=True
        )
        if "PATH" in current.stdout:
            existing = current.stdout.split("PATH")[-1].strip()
            existing = existing.split("REG_")[-1]
            existing = existing.split(None, 1)[-1].strip()
        else:
            existing = ""

        new_full_path = existing + os.pathsep + new_path if existing else new_path
        subprocess.run(
            ["setx", "PATH", new_full_path],
            check=True,
            capture_output=True
        )
        os.environ["PATH"] = get_current_path() + os.pathsep + new_path
        print(f"  Added to PATH: {new_path}")
        print(f"  Note: Restart your terminal for PATH changes to take effect.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  Failed to update PATH: {e}")
        return False
    except Exception as e:
        print(f"  Unexpected error: {e}")
        return False


def add_to_path_linux(new_path):
    """Add a directory to PATH in ~/.bashrc on Linux."""
    if is_path_in_env(new_path):
        print(f"  Already in PATH: {new_path}")
        return True
    bashrc = os.path.expanduser("~/.bashrc")
    export_line = f'\nexport PATH="$PATH:{new_path}"\n'
    try:
        with open(bashrc, "a") as f:
            f.write(export_line)
        os.environ["PATH"] = get_current_path() + os.pathsep + new_path
        print(f"  Added to PATH in ~/.bashrc: {new_path}")
        print(f"  Run 'source ~/.bashrc' to apply changes.")
        return True
    except Exception as e:
        print(f"  Failed to update ~/.bashrc: {e}")
        return False


def configure_tool_paths():
    """Find tools and add their directories to PATH if missing."""
    print("\n========================================")
    print("  eSim Tool Manager — Configure Paths")
    print("========================================")

    os_name = platform.system()
    config = load_config()
    results = {}

    tools_to_configure = ["ngspice", "kicad"]

    for tool_name in tools_to_configure:
        print(f"\n  Configuring {tool_name}...")

        if shutil.which(tool_name):
            print(f"  {tool_name} already accessible in PATH.")
            results[tool_name] = True
            continue

        if os_name == "Windows":
            found_path = find_tool_path_windows(tool_name)
            if found_path:
                print(f"  Found {tool_name} at: {found_path}")
                success = add_to_path_windows(found_path)
                results[tool_name] = success
                if success:
                    config["tools"][tool_name]["custom_path"] = found_path
            else:
                print(f"  Could not find {tool_name} in common locations.")
                print(f"  Please install it first using the installer.")
                results[tool_name] = False

        elif os_name == "Linux":
            found_path = shutil.which(tool_name)
            if found_path:
                tool_dir = os.path.dirname(found_path)
                success = add_to_path_linux(tool_dir)
                results[tool_name] = success
            else:
                print(f"  {tool_name} not found. Install it first.")
                results[tool_name] = False

    save_config(config)
    print("\n========================================")
    print("  Path Configuration Summary")
    print("========================================")
    for tool, success in results.items():
        icon = "+" if success else "x"
        status = "OK" if success else "NOT CONFIGURED"
        print(f"  [{icon}] {tool}: {status}")

    return results


def show_current_config():
    """Display the current configuration."""
    print("\n========================================")
    print("  eSim Tool Manager — Current Config")
    print("========================================")
    config = load_config()
    print(f"\n  Config file: {os.path.abspath(CONFIG_FILE)}")
    print(f"\n  Tools:")
    for tool, settings in config["tools"].items():
        print(f"\n    {tool}:")
        for key, value in settings.items():
            print(f"      {key}: {value}")
    print(f"\n  Environment:")
    for key, value in config["environment"].items():
        print(f"    {key}: {value}")


def set_config_value(tool_name, key, value):
    """Update a specific config value for a tool."""
    config = load_config()
    if tool_name in config["tools"]:
        config["tools"][tool_name][key] = value
        save_config(config)
        print(f"  Updated {tool_name}.{key} = {value}")
        return True
    else:
        print(f"  Unknown tool: {tool_name}")
        return False


if __name__ == "__main__":
    show_current_config()
    configure_tool_paths()