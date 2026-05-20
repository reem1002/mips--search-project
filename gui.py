"""
Searching System - MIPS Integration
GUI: Python Tkinter
Backend: MIPS Assembly running on MARS simulator
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import subprocess
import os
import sys
import tempfile

# ── Configuration ────────────────────────────────────────────────────────────
# Put Mars.jar in the same folder as this script, OR set full path here.
MARS_JAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Mars.jar")

MIPS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mips")
LINEAR_ASM = os.path.join(MIPS_DIR, "linear_search.asm")
BINARY_ASM = os.path.join(MIPS_DIR, "binary_search.asm")

# ── Color Palette ─────────────────────────────────────────────────────────────
BG_MAIN    = "#0b0f19"
BG_CARD    = "#1f2937"
BG_INPUT   = "#111827"
BG_SIDEBAR = "#111827"
PRIMARY    = "#6366f1"
SUCCESS    = "#10b981"
DANGER     = "#ef4444"
WARNING    = "#fbbf24"
TEXT_MAIN  = "#f3f4f6"
TEXT_MUTED = "#9ca3af"
BORDER     = "#374151"


# ── MARS Runner ───────────────────────────────────────────────────────────────
def run_mips(asm_file: str, array: list[int], target: int) -> dict:
    """
    Run a MIPS .asm file through MARS (headless) and parse the result.
    Returns: {"found": bool, "index": int, "log": str}
    """
    # Build the stdin string MARS will read via syscall 5
    # Order: size, then each element, then target
    stdin_lines = [str(len(array))]
    stdin_lines += [str(x) for x in array]
    stdin_lines.append(str(target))
    stdin_data = "\n".join(stdin_lines) + "\n"

    if not os.path.isfile(MARS_JAR):
        return {
            "found": False,
            "index": -1,
            "log": (
                f"[ERROR] Mars.jar not found at:\n  {MARS_JAR}\n\n"
                "Please download Mars.jar and place it next to this script.\n"
                "Download: https://courses.missouristate.edu/kenvollmar/mars/"
            ),
        }

    cmd = [
        "java", "-jar", MARS_JAR,
        "nc",           # no copyright header
        "sm",           # stop on main exit
        asm_file,
    ]

    try:
        result = subprocess.run(
            cmd,
            input=stdin_data,
            capture_output=True,
            text=True,
            timeout=10,
        )
        output = result.stdout + result.stderr
    except FileNotFoundError:
        return {
            "found": False,
            "index": -1,
            "log": "[ERROR] Java not found. Please install Java (JDK/JRE) and add it to PATH.",
        }
    except subprocess.TimeoutExpired:
        return {
            "found": False,
            "index": -1,
            "log": "[ERROR] MIPS execution timed out.",
        }

    # Parse output: MARS prints everything on one line, so search the full text
    import re
    found = False
    index = -1
    match = re.search(r'FOUND:(\d+)', output)
    if match:
        found = True
        index = int(match.group(1))
    elif 'NOT_FOUND' in output:
        found = False
        index = -1

    log = f"[MARS stdout]\n{result.stdout}\n[MARS stderr]\n{result.stderr}"
    return {"found": found, "index": index, "log": log}


# ── Main Application ──────────────────────────────────────────────────────────
class SearchingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Searching System v2.0 — MIPS Integration")
        self.geometry("950x680")
        self.configure(bg=BG_MAIN)
        self.resizable(True, True)

        self._build_header()
        self._build_body()
        self._build_statusbar()

        # live clock
        self._tick()

    # ── Header ────────────────────────────────────────────────────────────────
    def _build_header(self):
        hdr = tk.Frame(self, bg=BG_SIDEBAR, height=48)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        tk.Label(
            hdr, text="⬡  Searching System",
            bg=BG_SIDEBAR, fg=TEXT_MAIN,
            font=("Segoe UI", 13, "bold"),
        ).pack(side="left", padx=20)

        self.clock_var = tk.StringVar(value="00:00:00")
        tk.Label(
            hdr, textvariable=self.clock_var,
            bg=BG_SIDEBAR, fg=TEXT_MUTED,
            font=("Segoe UI", 10),
        ).pack(side="right", padx=20)

    # ── Body: sidebar + content ───────────────────────────────────────────────
    def _build_body(self):
        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True)

        self._build_sidebar(body)
        self._build_content(body)

    # ── Sidebar ───────────────────────────────────────────────────────────────
    def _build_sidebar(self, parent):
        sb = tk.Frame(parent, bg=BG_SIDEBAR, width=200)
        sb.pack(side="left", fill="y")
        sb.pack_propagate(False)

        pages = [
            ("🏠  Home",             "home"),
            ("📄  Linear ASM",       "linear_asm"),
            ("📄  Binary ASM",       "binary_asm"),
            ("❓  Help",             "help"),
            ("ℹ️   About",           "about"),
        ]

        self.nav_buttons: dict[str, tk.Button] = {}
        for label, page_id in pages:
            btn = tk.Button(
                sb, text=label,
                bg=BG_SIDEBAR, fg=TEXT_MUTED,
                font=("Segoe UI", 10),
                bd=0, padx=15, pady=10,
                anchor="w", cursor="hand2",
                activebackground=PRIMARY, activeforeground="white",
                command=lambda pid=page_id: self._switch_page(pid),
            )
            btn.pack(fill="x", padx=8, pady=2)
            self.nav_buttons[page_id] = btn

        # MIPS status indicator
        status_frame = tk.Frame(sb, bg=BG_CARD, padx=10, pady=10)
        status_frame.pack(side="bottom", fill="x", padx=10, pady=10)

        mars_ok = os.path.isfile(MARS_JAR)
        dot_color = SUCCESS if mars_ok else DANGER
        status_txt = "MARS: Ready" if mars_ok else "MARS: Not Found"

        tk.Label(status_frame, text="⬤ ", fg=dot_color, bg=BG_CARD,
                 font=("Segoe UI", 9)).pack(side="left")
        tk.Label(status_frame, text=status_txt, fg=TEXT_MUTED, bg=BG_CARD,
                 font=("Segoe UI", 9)).pack(side="left")

    # ── Content area (notebook of pages) ─────────────────────────────────────
    def _build_content(self, parent):
        self.pages: dict[str, tk.Frame] = {}
        self.content_host = tk.Frame(parent, bg=BG_MAIN)
        self.content_host.pack(side="left", fill="both", expand=True)

        self.pages["home"]       = self._page_home()
        self.pages["linear_asm"] = self._page_asm("linear")
        self.pages["binary_asm"] = self._page_asm("binary")
        self.pages["help"]       = self._page_help()
        self.pages["about"]      = self._page_about()

        self._switch_page("home")

    def _switch_page(self, page_id: str):
        for pid, frame in self.pages.items():
            frame.pack_forget()
        self.pages[page_id].pack(fill="both", expand=True)

        for pid, btn in self.nav_buttons.items():
            if pid == page_id:
                btn.configure(bg=PRIMARY, fg="white")
            else:
                btn.configure(bg=BG_SIDEBAR, fg=TEXT_MUTED)

    # ── Home Page ─────────────────────────────────────────────────────────────
    def _page_home(self) -> tk.Frame:
        frame = tk.Frame(self.content_host, bg=BG_MAIN)

        # ── Input card ────────────────────────────────────────────────────────
        input_card = tk.Frame(frame, bg=BG_CARD, padx=20, pady=20)
        input_card.place(relx=0.02, rely=0.02, relwidth=0.46, relheight=0.52)

        tk.Label(input_card, text="Input Section", bg=BG_CARD, fg=TEXT_MAIN,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 12))

        # Array input
        tk.Label(input_card, text="Array Elements (comma-separated)",
                 bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        self.array_var = tk.StringVar(value="5, 8, 2, 10, 7")
        tk.Entry(input_card, textvariable=self.array_var,
                 bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=TEXT_MAIN,
                 relief="flat", font=("Segoe UI", 11), bd=6).pack(fill="x", pady=(4, 12))

        # Target input
        tk.Label(input_card, text="Search Target",
                 bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        self.target_var = tk.StringVar(value="10")
        tk.Entry(input_card, textvariable=self.target_var,
                 bg=BG_INPUT, fg=TEXT_MAIN, insertbackground=TEXT_MAIN,
                 relief="flat", font=("Segoe UI", 11), bd=6).pack(fill="x", pady=(4, 12))

        # Radio buttons
        tk.Label(input_card, text="Search Method",
                 bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        self.method_var = tk.StringVar(value="linear")
        radio_frame = tk.Frame(input_card, bg=BG_CARD)
        radio_frame.pack(anchor="w", pady=(4, 16))

        for text, value in [("Linear Search", "linear"), ("Binary Search", "binary")]:
            tk.Radiobutton(
                radio_frame, text=text, variable=self.method_var, value=value,
                bg=BG_CARD, fg=TEXT_MAIN, selectcolor=BG_INPUT,
                activebackground=BG_CARD, font=("Segoe UI", 10),
            ).pack(side="left", padx=(0, 20))

        # Buttons
        btn_frame = tk.Frame(input_card, bg=BG_CARD)
        btn_frame.pack(fill="x")
        tk.Button(
            btn_frame, text="🔍  Run MIPS Search", bg=SUCCESS, fg="white",
            font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2",
            padx=10, pady=8, command=self._execute_search,
        ).pack(side="left", expand=True, fill="x", padx=(0, 8))
        tk.Button(
            btn_frame, text="↺  Clear", bg=BG_INPUT, fg=TEXT_MUTED,
            font=("Segoe UI", 11), relief="flat", cursor="hand2",
            padx=10, pady=8, command=self._clear,
        ).pack(side="left")

        # ── Output card ───────────────────────────────────────────────────────
        out_card = tk.Frame(frame, bg=BG_CARD, padx=20, pady=20)
        out_card.place(relx=0.51, rely=0.02, relwidth=0.47, relheight=0.52)

        tk.Label(out_card, text="Output / Result", bg=BG_CARD, fg=TEXT_MAIN,
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", pady=(0, 12))

        # Status label
        self.status_var   = tk.StringVar(value="Ready")
        self.status_color = tk.StringVar(value=SUCCESS)
        self.status_lbl = tk.Label(
            out_card, textvariable=self.status_var,
            bg=BG_CARD, fg=SUCCESS, font=("Segoe UI", 14, "bold"),
        )
        self.status_lbl.pack(pady=6)

        # Index / Element tiles
        tiles = tk.Frame(out_card, bg=BG_CARD)
        tiles.pack(fill="x", pady=10)

        self.index_var   = tk.StringVar(value="-")
        self.element_var = tk.StringVar(value="-")

        for label_txt, var, col in [
            ("Position (Index)", self.index_var, 0),
            ("Element Found",    self.element_var, 1),
        ]:
            tile = tk.Frame(tiles, bg=BG_INPUT, padx=10, pady=10)
            tile.grid(row=0, column=col, padx=6, sticky="ew")
            tiles.columnconfigure(col, weight=1)
            tk.Label(tile, text=label_txt, bg=BG_INPUT, fg=TEXT_MUTED,
                     font=("Segoe UI", 8)).pack()
            tk.Label(tile, textvariable=var, bg=BG_INPUT, fg=SUCCESS,
                     font=("Segoe UI", 16, "bold")).pack()

        # Array visual tags
        tk.Label(out_card, text="Array Visualization",
                 bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(anchor="w", pady=(8, 2))
        self.tags_frame = tk.Frame(out_card, bg=BG_INPUT, padx=8, pady=8)
        self.tags_frame.pack(fill="x")

        # ── Console ───────────────────────────────────────────────────────────
        console_frame = tk.Frame(frame, bg=BG_MAIN)
        console_frame.place(relx=0.02, rely=0.56, relwidth=0.96, relheight=0.42)

        tk.Label(console_frame, text="⌨  MIPS Console / MARS Output",
                 bg=BG_MAIN, fg=TEXT_MUTED, font=("Segoe UI", 9)).pack(anchor="w")

        self.console = scrolledtext.ScrolledText(
            console_frame,
            bg="#070a12", fg="#e5e7eb",
            font=("Courier New", 9),
            relief="flat", bd=0, state="disabled",
            insertbackground=TEXT_MAIN,
        )
        self.console.pack(fill="both", expand=True, pady=(4, 0))
        self.console.tag_config("blue",   foreground="#38bdf8")
        self.console.tag_config("yellow", foreground=WARNING)
        self.console.tag_config("green",  foreground=SUCCESS)
        self.console.tag_config("red",    foreground=DANGER)

        self._console_write(">>> System initialized. MIPS backend ready.\n", "green")

        return frame

    # ── ASM Viewer Pages ──────────────────────────────────────────────────────
    def _page_asm(self, algo: str) -> tk.Frame:
        frame = tk.Frame(self.content_host, bg=BG_MAIN, padx=20, pady=20)
        asm_file = LINEAR_ASM if algo == "linear" else BINARY_ASM
        title = "Linear Search" if algo == "linear" else "Binary Search"

        tk.Label(frame, text=f"MIPS Assembly — {title}",
                 bg=BG_MAIN, fg=TEXT_MAIN, font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 10))

        code_box = scrolledtext.ScrolledText(
            frame, bg="#070a12", fg="#e5e7eb",
            font=("Courier New", 10), relief="flat", bd=0,
        )
        code_box.pack(fill="both", expand=True)

        try:
            with open(asm_file, "r") as f:
                code_box.insert("1.0", f.read())
        except FileNotFoundError:
            code_box.insert("1.0", f"# File not found: {asm_file}")

        code_box.configure(state="disabled")
        return frame

    # ── Help Page ─────────────────────────────────────────────────────────────
    def _page_help(self) -> tk.Frame:
        frame = tk.Frame(self.content_host, bg=BG_MAIN, padx=30, pady=30)
        tk.Label(frame, text="How to Use", bg=BG_MAIN, fg=TEXT_MAIN,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 10))

        lines = [
            "1. Enter array elements separated by commas.",
            "2. For Binary Search, make sure the array is sorted (ascending).",
            "3. Enter the value you want to search for.",
            "4. Choose Linear Search or Binary Search.",
            "5. Click 'Run MIPS Search' — the app launches MARS, feeds your",
            "   data, and shows the real MIPS output.",
            "",
            "Requirements:",
            "  • Java must be installed (java -version should work).",
            "  • Mars.jar must be in the same folder as this script.",
            "    Download: https://courses.missouristate.edu/kenvollmar/mars/",
        ]
        for line in lines:
            tk.Label(frame, text=line, bg=BG_MAIN, fg=TEXT_MUTED,
                     font=("Segoe UI", 10), justify="left").pack(anchor="w")
        return frame

    # ── About Page ────────────────────────────────────────────────────────────
    def _page_about(self) -> tk.Frame:
        frame = tk.Frame(self.content_host, bg=BG_MAIN, padx=30, pady=30)
        info = [
            ("Course",      "Computer Architecture / MIPS"),
            ("Professor",   "Dr. Mohamed Shoala"),
            ("Assistant",   "Eng. Ahmed Ramadan"),
            ("Semester",    "Second Semester 2025-2026"),
            ("Students",    "Reem Mohamed Abdelfatah Mostafa"),
            ("",            "Gehad Mohamed Ahmed Abu Shahin"),
            ("",            "Mayada Mohamed"),
            ("Backend",     "MIPS Assembly (MARS Simulator)"),
            ("Frontend",    "Python 3 - Tkinter"),
            ("Integration", "subprocess -> MARS CLI -> stdout parsing"),
        ]
        tk.Label(frame, text="About This Project", bg=BG_MAIN, fg=TEXT_MAIN,
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 14))
        for key, val in info:
            row = tk.Frame(frame, bg=BG_MAIN)
            row.pack(anchor="w", pady=3)
            tk.Label(row, text=f"{key}:", bg=BG_MAIN, fg=PRIMARY,
                     font=("Segoe UI", 10, "bold"), width=14, anchor="w").pack(side="left")
            tk.Label(row, text=val, bg=BG_MAIN, fg=TEXT_MUTED,
                     font=("Segoe UI", 10)).pack(side="left")
        return frame

    # ── Status bar ────────────────────────────────────────────────────────────
    def _build_statusbar(self):
        bar = tk.Frame(self, bg=BG_SIDEBAR, height=28)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        self.status_bar_var = tk.StringVar(value="Ready")
        tk.Label(bar, textvariable=self.status_bar_var,
                 bg=BG_SIDEBAR, fg=TEXT_MUTED, font=("Segoe UI", 8)).pack(side="left", padx=15)
        tk.Label(bar, text="Searching System v2.0 — MIPS Integration",
                 bg=BG_SIDEBAR, fg=TEXT_MUTED, font=("Segoe UI", 8)).pack(side="right", padx=15)

    # ── Clock ─────────────────────────────────────────────────────────────────
    def _tick(self):
        import time
        self.clock_var.set(time.strftime("%I:%M:%S %p"))
        self.after(1000, self._tick)

    # ── Console helpers ───────────────────────────────────────────────────────
    def _console_write(self, text: str, tag: str = ""):
        self.console.configure(state="normal")
        if tag:
            self.console.insert("end", text, tag)
        else:
            self.console.insert("end", text)
        self.console.see("end")
        self.console.configure(state="disabled")

    def _console_clear(self):
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")

    # ── Array visualization ───────────────────────────────────────────────────
    def _render_tags(self, array: list[int], highlight_idx: int):
        for widget in self.tags_frame.winfo_children():
            widget.destroy()
        for i, val in enumerate(array):
            fg = PRIMARY if i == highlight_idx else TEXT_MUTED
            bd_color = PRIMARY if i == highlight_idx else BORDER
            lbl = tk.Label(
                self.tags_frame, text=str(val),
                bg=BG_INPUT, fg=fg,
                font=("Segoe UI", 10, "bold" if i == highlight_idx else "normal"),
                padx=8, pady=4, relief="solid", bd=1,
            )
            lbl.pack(side="left", padx=3)

    # ── Search execution ──────────────────────────────────────────────────────
    def _execute_search(self):
        # --- parse inputs ---
        raw_array  = self.array_var.get().strip()
        raw_target = self.target_var.get().strip()
        method     = self.method_var.get()

        if not raw_array or not raw_target:
            messagebox.showwarning("Input Error", "Please fill in array and target fields.")
            return

        try:
            array = [int(x.strip()) for x in raw_array.split(",") if x.strip()]
            target = int(raw_target)
        except ValueError:
            messagebox.showerror("Input Error", "Array elements and target must be integers.")
            return

        if not array:
            messagebox.showwarning("Input Error", "Array cannot be empty.")
            return

        asm_file = LINEAR_ASM if method == "linear" else BINARY_ASM

        # --- warn about unsorted binary search ---
        if method == "binary" and array != sorted(array):
            self._console_write(
                "⚠ WARNING: Binary Search requires a sorted array. "
                "Results may be inaccurate.\n", "yellow"
            )

        # --- log to console ---
        self._console_clear()
        algo_name = "Linear" if method == "linear" else "Binary"
        self._console_write(f">>> Launching MARS — {algo_name} Search\n", "blue")
        self._console_write(f">>> Array : {array}\n", "blue")
        self._console_write(f">>> Target: {target}\n", "blue")
        self._console_write(f">>> ASM   : {asm_file}\n\n", "blue")

        self.status_bar_var.set("Running MIPS...")
        self.update()

        # --- run MIPS ---
        result = run_mips(asm_file, array, target)

        # --- console: MARS output ---
        self._console_write("─── MARS Output ────────────────────────────\n", "yellow")
        self._console_write(result["log"] + "\n")

        # --- update UI ---
        if result["found"]:
            idx = result["index"]
            self.status_var.set("Element Found ✔")
            self.status_lbl.configure(fg=SUCCESS)
            self.index_var.set(str(idx))
            self.element_var.set(str(target))
            self._render_tags(array, idx)
            self._console_write(
                f">>> RESULT: Found at index {idx} → value {target}\n", "green"
            )
            self.status_bar_var.set(f"Found at index {idx}")
        else:
            self.status_var.set("Not Found ✘")
            self.status_lbl.configure(fg=DANGER)
            self.index_var.set("-1")
            self.element_var.set("N/F")
            self._render_tags(array, -1)
            self._console_write(
                f">>> RESULT: {target} not found in array. $v0 = -1\n", "red"
            )
            self.status_bar_var.set("Not Found")

    def _clear(self):
        self.array_var.set("")
        self.target_var.set("")
        self.index_var.set("-")
        self.element_var.set("-")
        self.status_var.set("Ready")
        self.status_lbl.configure(fg=SUCCESS)
        for widget in self.tags_frame.winfo_children():
            widget.destroy()
        self._console_clear()
        self._console_write(">>> Buffer cleared. Ready.\n", "green")
        self.status_bar_var.set("Ready")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = SearchingApp()
    app.mainloop()