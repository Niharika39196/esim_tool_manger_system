import sys
from tool_manager.ui import main as cli_main
from tool_manager.gui import launch_gui


if __name__ == "__main__":
    if len(sys.argv) == 1:
        launch_gui()
    else:
        cli_main()