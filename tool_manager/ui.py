import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tool_manager.installer import install_tool, install_all_tools, TOOLS as INSTALL_TOOLS
from tool_manager.updater import update_tool, update_all_tools, check_versions
from tool_manager.checker import check_all_dependencies, install_missing_python_packages
from tool_manager.config import configure_tool_paths, show_current_config, set_config_value


BANNER = """
========================================
   eSim Automated Tool Manager v1.0
   FOSSEE Summer Fellowship 2026
========================================
"""


def cmd_install(args):
    """Handle the install command."""
    if args.tool == "all":
        install_all_tools()
    elif args.tool in INSTALL_TOOLS:
        install_tool(args.tool)
    else:
        print(f"\n  Unknown tool: '{args.tool}'")
        print(f"  Available tools: all, {', '.join(INSTALL_TOOLS.keys())}")


def cmd_update(args):
    """Handle the update command."""
    if args.tool == "all":
        update_all_tools()
    elif args.tool in INSTALL_TOOLS:
        update_tool(args.tool)
    else:
        print(f"\n  Unknown tool: '{args.tool}'")
        print(f"  Available tools: all, {', '.join(INSTALL_TOOLS.keys())}")


def cmd_check(args):
    """Handle the check command."""
    ok, missing = check_all_dependencies()
    if not ok and args.fix:
        print("\n  Auto-fixing missing Python packages...")
        install_missing_python_packages()
        print("\n  Re-checking...")
        check_all_dependencies()


def cmd_config(args):
    """Handle the config command."""
    if args.show:
        show_current_config()
    elif args.fix_paths:
        configure_tool_paths()
    elif args.set:
        parts = args.set.split(".")
        if len(parts) == 3:
            tool, key, value = parts
            set_config_value(tool, key, value)
        else:
            print("  Usage: --set tool_name.key.value")
            print("  Example: --set ngspice.enabled.true")
    else:
        show_current_config()
        configure_tool_paths()


def cmd_versions(args):
    """Handle the versions command."""
    check_versions()


def interactive_menu():
    """Show an interactive menu for users who run with no arguments."""
    print(BANNER)
    print("  What would you like to do?\n")
    print("  [1] Check all dependencies")
    print("  [2] Install all tools")
    print("  [3] Update all tools")
    print("  [4] Configure tool paths")
    print("  [5] Show current config")
    print("  [6] Show tool versions")
    print("  [0] Exit")
    print()

    while True:
        choice = input("  Enter choice (0-6): ").strip()

        if choice == "1":
            ok, missing = check_all_dependencies()
            if not ok:
                fix = input("\n  Auto-fix missing Python packages? (y/n): ")
                if fix.lower() == "y":
                    install_missing_python_packages()
                    check_all_dependencies()

        elif choice == "2":
            confirm = input("\n  Install all eSim tools? (y/n): ")
            if confirm.lower() == "y":
                install_all_tools()

        elif choice == "3":
            confirm = input("\n  Update all installed tools? (y/n): ")
            if confirm.lower() == "y":
                update_all_tools()

        elif choice == "4":
            configure_tool_paths()

        elif choice == "5":
            show_current_config()

        elif choice == "6":
            check_versions()

        elif choice == "0":
            print("\n  Goodbye!")
            sys.exit(0)

        else:
            print("  Invalid choice. Please enter a number between 0 and 6.")
            continue

        print()
        print("  [1] Check dependencies  [2] Install  [3] Update")
        print("  [4] Configure paths     [5] Config   [6] Versions  [0] Exit")
        print()


def main():
    """Main entry point — parse CLI args or show interactive menu."""
    parser = argparse.ArgumentParser(
        prog="esim-tool-manager",
        description="Automated Tool Manager for eSim — FOSSEE Fellowship 2026"
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # install command
    p_install = subparsers.add_parser("install", help="Install a tool")
    p_install.add_argument(
        "tool",
        choices=list(INSTALL_TOOLS.keys()) + ["all"],
        help="Tool to install (or 'all')"
    )
    p_install.set_defaults(func=cmd_install)

    # update command
    p_update = subparsers.add_parser("update", help="Update a tool")
    p_update.add_argument(
        "tool",
        choices=list(INSTALL_TOOLS.keys()) + ["all"],
        help="Tool to update (or 'all')"
    )
    p_update.set_defaults(func=cmd_update)

    # check command
    p_check = subparsers.add_parser("check", help="Check all dependencies")
    p_check.add_argument(
        "--fix",
        action="store_true",
        help="Auto-fix missing Python packages"
    )
    p_check.set_defaults(func=cmd_check)

    # config command
    p_config = subparsers.add_parser("config", help="Manage configuration")
    p_config.add_argument("--show", action="store_true", help="Show current config")
    p_config.add_argument("--fix-paths", action="store_true", help="Fix tool PATH entries")
    p_config.add_argument("--set", metavar="tool.key.value", help="Set a config value")
    p_config.set_defaults(func=cmd_config)

    # versions command
    p_versions = subparsers.add_parser("versions", help="Show installed versions")
    p_versions.set_defaults(func=cmd_versions)

    args = parser.parse_args()

    if args.command is None:
        interactive_menu()
    else:
        print(BANNER)
        args.func(args)


if __name__ == "__main__":
    main()