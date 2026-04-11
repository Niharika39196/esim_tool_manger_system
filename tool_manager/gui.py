import tkinter as tk
from tkinter import ttk
from tkinter import scrolledtext
import threading
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tool_manager.installer import install_tool, install_all_tools, TOOLS
from tool_manager.updater import update_tool, update_all_tools, check_versions
from tool_manager.checker import check_all_dependencies, install_missing_python_packages
from tool_manager.config import configure_tool_paths, show_current_config


class RedirectOutput:
    """Redirect print statements to the GUI text box."""
    def __init__(self, text_widget):
        self.text_widget = text_widget

    def write(self, string):
        self.text_widget.configure(state="normal")
        self.text_widget.insert(tk.END, string)
        self.text_widget.see(tk.END)
        self.text_widget.configure(state="disabled")

    def flush(self):
        pass


class ESimToolManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("eSim Automated Tool Manager v1.0")
        self.root.geometry("750x600")
        self.root.resizable(True, True)
        self.root.configure(bg="#f5f5f5")

        self.build_ui()
        self.redirect_output()

    def build_ui(self):
        """Build the entire GUI layout."""

        # --- Header ---
        header = tk.Frame(self.root, bg="#2e7d32", pady=12)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="eSim Automated Tool Manager",
            font=("Helvetica", 18, "bold"),
            bg="#2e7d32",
            fg="white"
        ).pack()

        tk.Label(
            header,
            text="FOSSEE Summer Fellowship 2026 — Task 5",
            font=("Helvetica", 10),
            bg="#2e7d32",
            fg="#c8e6c9"
        ).pack()

        # --- Tool selector ---
        selector_frame = tk.Frame(self.root, bg="#f5f5f5", pady=10)
        selector_frame.pack(fill=tk.X, padx=20)

        tk.Label(
            selector_frame,
            text="Select Tool:",
            font=("Helvetica", 11),
            bg="#f5f5f5"
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.tool_var = tk.StringVar(value="all")
        tools = ["all"] + list(TOOLS.keys())
        self.tool_dropdown = ttk.Combobox(
            selector_frame,
            textvariable=self.tool_var,
            values=tools,
            state="readonly",
            width=15,
            font=("Helvetica", 11)
        )
        self.tool_dropdown.pack(side=tk.LEFT)

        # --- Buttons ---
        btn_frame = tk.Frame(self.root, bg="#f5f5f5", pady=5)
        btn_frame.pack(fill=tk.X, padx=20)

        buttons = [
            ("Install", self.run_install, "#1976d2"),
            ("Update", self.run_update, "#f57c00"),
            ("Check Dependencies", self.run_check, "#7b1fa2"),
            ("Configure Paths", self.run_config, "#00796b"),
            ("Show Versions", self.run_versions, "#455a64"),
        ]

        for text, command, color in buttons:
            tk.Button(
                btn_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=("Helvetica", 10, "bold"),
                relief=tk.FLAT,
                padx=12,
                pady=8,
                cursor="hand2",
                activebackground=color,
                activeforeground="white"
            ).pack(side=tk.LEFT, padx=5, pady=5)

        # --- Clear button ---
        tk.Button(
            btn_frame,
            text="Clear",
            command=self.clear_output,
            bg="#e0e0e0",
            fg="#333333",
            font=("Helvetica", 10),
            relief=tk.FLAT,
            padx=12,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.RIGHT, padx=5, pady=5)

        # --- Status bar ---
        self.status_var = tk.StringVar(value="Ready")
        status_bar = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Helvetica", 10),
            bg="#e8f5e9",
            fg="#2e7d32",
            anchor="w",
            padx=10,
            pady=4
        )
        status_bar.pack(fill=tk.X, padx=20)

        # --- Output box ---
        output_frame = tk.Frame(self.root, bg="#f5f5f5")
        output_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        tk.Label(
            output_frame,
            text="Output:",
            font=("Helvetica", 11, "bold"),
            bg="#f5f5f5",
            anchor="w"
        ).pack(fill=tk.X)

        self.output_box = scrolledtext.ScrolledText(
            output_frame,
            font=("Courier", 10),
            bg="#1e1e1e",
            fg="#d4d4d4",
            state="disabled",
            wrap=tk.WORD,
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.output_box.pack(fill=tk.BOTH, expand=True)

        # --- Footer ---
        footer = tk.Frame(self.root, bg="#eeeeee", pady=6)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        tk.Label(
            footer,
            text="FOSSEE Summer Fellowship 2026  |  github.com/Niharika39196/esim_tool_manger_system",
            font=("Helvetica", 9),
            bg="#eeeeee",
            fg="#888888"
        ).pack()

    def redirect_output(self):
        """Redirect all print statements to the output box."""
        redirector = RedirectOutput(self.output_box)
        sys.stdout = redirector
        sys.stderr = redirector

    def set_status(self, message, color="#2e7d32"):
        self.status_var.set(message)
        self.root.nametowidget(
            self.root.winfo_children()[2]
        ).configure(fg=color)

    def clear_output(self):
        self.output_box.configure(state="normal")
        self.output_box.delete(1.0, tk.END)
        self.output_box.configure(state="disabled")
        self.status_var.set("Ready")

    def run_in_thread(self, func, status_msg):
        """Run a function in a background thread so GUI doesn't freeze."""
        self.status_var.set(f"Running: {status_msg}...")
        thread = threading.Thread(target=func, daemon=True)
        thread.start()
        self.root.after(100, lambda: self.check_thread(thread, status_msg))

    def check_thread(self, thread, status_msg):
        if thread.is_alive():
            self.root.after(100, lambda: self.check_thread(thread, status_msg))
        else:
            self.status_var.set(f"Done: {status_msg}")

    def run_install(self):
        tool = self.tool_var.get()
        if tool == "all":
            self.run_in_thread(install_all_tools, "Installing all tools")
        else:
            self.run_in_thread(
                lambda: install_tool(tool),
                f"Installing {tool}"
            )

    def run_update(self):
        tool = self.tool_var.get()
        if tool == "all":
            self.run_in_thread(update_all_tools, "Updating all tools")
        else:
            self.run_in_thread(
                lambda: update_tool(tool),
                f"Updating {tool}"
            )

    def run_check(self):
        self.run_in_thread(
            lambda: check_all_dependencies(),
            "Checking dependencies"
        )

    def run_config(self):
        self.run_in_thread(configure_tool_paths, "Configuring paths")

    def run_versions(self):
        self.run_in_thread(check_versions, "Fetching versions")


def launch_gui():
    """Launch the GUI window."""
    root = tk.Tk()
    app = ESimToolManagerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()