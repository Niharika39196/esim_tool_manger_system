# eSim Automated Tool Manager
FOSSEE Summer Fellowship 2026 — Task 5

eSim is an open-source EDA tool for circuit design, simulation, analysis, and PCB design. It integrates several external tools and libraries to provide a seamless environment for engineers and researchers. Managing these tools manually can be tedious, especially when considering updates, compatibility, and user-specific configurations.

This is the tool designed for eSim that automates the installation, configuration, update, and management of external tools and dependencies.

---

## What can this tool do?

- Installs Ngspice and KiCad automatically without any manual steps
- Checks for updates of external tools and updates them with minimal intervention
- Automates configuration of installed tools, handles PATH management and environment variable settings
- Checks for missing dependencies and reports them clearly
- Provides a simple user-friendly CLI menu so you don't have to memorize any commands

---


## Requirements

- A computer running Windows 10/11 or Ubuntu Linux
- Python 3.6 or above installed on your system
- Internet connection (needed to download tools)
- winget should be available on Windows (it comes pre-installed on Windows 11)

---

## How to install and run this tool

**Step 1 — Download the project:**
```bash
git clone https://github.com/Niharika39196/esim_tool_manger_system.git
cd esim_tool_manger_system
```

**Step 2 — Open Command Prompt and go to the project folder:**
```bash
cd C:\Users\YourName\esim_tool_manger_system
```

**Step 3 — Run the tool:**
```bash
python main.py
```

**Step 4 — You will see a menu like this. Just type a number and press Enter:**

---

## Commands you can use

Check if everything is installed correctly:
```bash
python main.py check
```

Install all tools automatically:
```bash
python main.py install all
```

Install one specific tool:
```bash
python main.py install ngspice
```

Update all tools:
```bash
python main.py update all
```

See which versions are installed:
```bash
python main.py versions
```

Fix PATH and configuration:
```bash
python main.py config --fix-paths
```

---

## Future Scope

This tool is built as a foundation that can be extended further:

- Add a GUI interface using Tkinter for users who are not comfortable with command line
- Support for macOS using Homebrew package manager
- Add version pinning — ability to install a specific older version of a tool
- Automatic scheduled update checks running in the background
- Support for more eSim dependencies like OpenModelica and Verilator
- Docker support so eSim tools can run in an isolated container
- Rollback feature — if an installation fails, automatically restore previous state

---

## Technologies Used

- **Python 3** — main programming language
- **subprocess** — to run system installation commands from Python
- **argparse** — to build the CLI commands and menu
- **shutil and os** — to check if tools exist and manage file paths
- **platform** — to detect whether the system is Windows or Linux
- **json** — to save and load the configuration file
- **winget** — Windows package manager for installing tools
- **Chocolatey** — backup Windows package manager if winget fails
- **apt-get** — Linux package manager for installing tools
- **Git** — version control for managing the project code

---

## Author

**Niharika Thakur**
FOSSEE Summer Fellowship 2026 Applicant
GitHub: https://github.com/Niharika39196

*This project was submitted as part of FOSSEE Summer Fellowship 2026 — Task 5: Automated Tool Manager for eSim*
