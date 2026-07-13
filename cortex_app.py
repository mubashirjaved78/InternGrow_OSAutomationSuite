"""
Cortex - OS Automation Suite
A professional, modern-themed desktop utility combining automated file
sorting, regex-based text extraction, and targeted web scraping.

Task 3: Multi-Functional OS Automation Suite (InternGrow Python Programming Track)

Upgrade Feature Implemented:
A unified script that categorizes directories by file type, compresses
log files into zip archives, and fires a desktop notification on completion.

Author: Mubashir Javed
"""

import tkinter as tk
from tkinter import font, filedialog, messagebox, scrolledtext
import threading
import os
from datetime import datetime

from file_sorter import scan_directory, sort_files, compress_logs
from text_extractor import extract, PATTERNS
from web_scraper import scrape
from notifier import send_notification

APP_NAME = "Cortex"
APP_TAGLINE = "OS Automation Suite"

# THEMES
THEMES = {
    "dark": {
        "bg": "#0f0f1a",
        "header_1": "#6366f1",
        "header_2": "#8b5cf6",
        "header_shadow": "#4c1d95",
        "panel_bg": "#14141f",
        "card_bg": "#1a1a29",
        "input_bg": "#24243a",
        "text_primary": "#e4e4f0",
        "text_secondary": "#8888a8",
        "accent": "#a78bfa",
        "accent_2": "#6366f1",
        "success": "#4ade80",
        "error": "#f87171",
        "border": "#2e2e45",
        "tab_active_bg": "#24243a",
        "tab_inactive_bg": "#14141f",
        "title_text": "#ffffff",
        "subtitle_text": "#d8d8f8",
        "button_hover": "#7b7ff5",
    },
    "light": {
        "bg": "#f4f4fb",
        "header_1": "#6366f1",
        "header_2": "#8b5cf6",
        "header_shadow": "#c7d2fe",
        "panel_bg": "#ffffff",
        "card_bg": "#f0f0fa",
        "input_bg": "#eeeef7",
        "text_primary": "#26263a",
        "text_secondary": "#6b6b85",
        "accent": "#6d28d9",
        "accent_2": "#6366f1",
        "success": "#16a34a",
        "error": "#dc2626",
        "border": "#dcdcf0",
        "tab_active_bg": "#ffffff",
        "tab_inactive_bg": "#eeeef7",
        "title_text": "#ffffff",
        "subtitle_text": "#eeeeff",
        "button_hover": "#7b7ff5",
    }
}


def draw_rounded_rect(canvas, x1, y1, x2, y2, radius, **kwargs):
    points = [
        x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
        x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


# MAIN APPLICATION
class CortexApp:
    def __init__(self, root):
        self.root = root
        self.theme_name = "dark"
        self.colors = THEMES[self.theme_name]
        self.current_tab = "dashboard"
        self.stats = {"files_sorted": 0, "logs_compressed": 0, "extractions_run": 0, "scrapes_run": 0}
        self.last_sort_directory = None

        self._setup_window()
        self._setup_fonts()
        self._build_header()
        self._build_tab_bar()
        self._build_content_area()
        self._show_tab("dashboard")

    # -------------------- SETUP --------------------
    def _setup_window(self):
        self.root.title(f"{APP_NAME} — {APP_TAGLINE}")
        self.root.geometry("960x740")
        self.root.minsize(760, 560)
        self.root.configure(bg=self.colors["bg"])
        self._set_app_icon()

    def _set_app_icon(self):
        try:
            icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cortex_icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass

    def _setup_fonts(self):
        self.font_title = font.Font(family="Segoe UI", size=16, weight="bold")
        self.font_subtitle = font.Font(family="Segoe UI", size=9)
        self.font_heading = font.Font(family="Segoe UI", size=13, weight="bold")
        self.font_body = font.Font(family="Segoe UI", size=10)
        self.font_small = font.Font(family="Segoe UI", size=8)
        self.font_tab = font.Font(family="Segoe UI", size=10, weight="bold")

    # -------------------- HEADER --------------------
    def _build_header(self):
        self.header_height = 84
        self.header_canvas = tk.Canvas(self.root, height=self.header_height,
                                        highlightthickness=0, bg=self.colors["header_1"])
        self.header_canvas.pack(fill="x", side="top")
        self.header_canvas.bind("<Configure>", self._redraw_header)
        self.header_canvas.bind("<Button-1>", self._on_header_click)

    def _redraw_header(self, event=None):
        width = event.width if event else self.header_canvas.winfo_width()
        if width < 2:
            return
        self.header_canvas.delete("all")
        c = self.colors

        steps = 80
        c1 = self._hex_to_rgb(c["header_1"])
        c2 = self._hex_to_rgb(c["header_2"])
        step_width = width / steps
        for i in range(steps):
            ratio = i / steps
            r = int(c1[0] + (c2[0] - c1[0]) * ratio)
            g = int(c1[1] + (c2[1] - c1[1]) * ratio)
            b = int(c1[2] + (c2[2] - c1[2]) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"
            x0 = i * step_width
            x1 = x0 + step_width + 1
            self.header_canvas.create_rectangle(x0, 0, x1, self.header_height,
                                                 fill=color, outline=color)

        self.header_canvas.create_rectangle(0, self.header_height - 3, width,
                                             self.header_height, fill=c["header_shadow"], outline="")

        # Icon badge (hexagon-ish using circle for simplicity)
        icon_x, icon_y, icon_r = 42, 42, 22
        self.header_canvas.create_oval(icon_x - icon_r, icon_y - icon_r, icon_x + icon_r, icon_y + icon_r,
                                        fill="#ffffff", outline="")
        self.header_canvas.create_text(icon_x, icon_y, text="⚙", font=("Segoe UI Symbol", 18), fill=c["header_1"])

        self.header_canvas.create_text(78, 30, text=APP_NAME, font=self.font_title,
                                        fill=c["title_text"], anchor="w")
        self.header_canvas.create_text(78, 54, text=APP_TAGLINE, font=self.font_subtitle,
                                        fill=c["subtitle_text"], anchor="w")

        # Theme toggle button (top-right)
        theme_icon = "☀" if self.theme_name == "dark" else "🌙"
        self.header_canvas.create_text(width - 30, 30, text=theme_icon, font=("Segoe UI Emoji", 15),
                                        fill=c["title_text"])
        self.header_canvas.create_text(width - 30, 50, text="Theme", font=("Segoe UI", 6),
                                        fill=c["subtitle_text"])

    def _on_header_click(self, event):
        width = self.header_canvas.winfo_width()
        if event.y < 45 and width - 45 <= event.x <= width - 15:
            self._toggle_theme()

    @staticmethod
    def _hex_to_rgb(hex_color):
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))

    def _toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.colors = THEMES[self.theme_name]
        self._apply_theme()

    def _apply_theme(self):
        self.root.configure(bg=self.colors["bg"])
        self._redraw_header()
        self._refresh_tab_bar_colors()
        self._show_tab(self.current_tab)

    # -------------------- TAB BAR --------------------
    def _build_tab_bar(self):
        c = self.colors
        self.tab_bar_frame = tk.Frame(self.root, bg=c["panel_bg"], height=44)
        self.tab_bar_frame.pack(fill="x", side="top")
        self.tab_bar_frame.pack_propagate(False)

        self.tabs = [
            ("dashboard", "🏠 Dashboard"),
            ("sorter", "📁 File Sorter"),
            ("extractor", "🔍 Regex Extractor"),
            ("scraper", "🌐 Web Scraper"),
        ]

        self.tab_buttons = {}
        for tab_id, label in self.tabs:
            btn = tk.Label(
                self.tab_bar_frame, text=label, font=self.font_tab,
                padx=18, pady=10, cursor="hand2"
            )
            btn.pack(side="left", fill="y")
            btn.bind("<Button-1>", lambda e, t=tab_id: self._show_tab(t))
            self.tab_buttons[tab_id] = btn

        self._refresh_tab_bar_colors()

    def _refresh_tab_bar_colors(self):
        """Updates tab button colors in place — never destroys/repacks the
        tab bar, which would otherwise break the header/tabs/content stacking order."""
        c = self.colors
        for tab_id, btn in self.tab_buttons.items():
            is_active = tab_id == self.current_tab
            btn.configure(
                bg=c["tab_active_bg"] if is_active else c["tab_inactive_bg"],
                fg=c["accent"] if is_active else c["text_secondary"],
            )
        self.tab_bar_frame.configure(bg=c["panel_bg"])

    # -------------------- CONTENT AREA (scrollable) --------------------
    def _build_content_area(self):
        c = self.colors
        outer = tk.Frame(self.root, bg=c["panel_bg"])
        outer.pack(fill="both", expand=True)

        self.content_canvas = tk.Canvas(outer, bg=c["panel_bg"], highlightthickness=0)
        scrollbar = tk.Scrollbar(outer, orient="vertical", command=self.content_canvas.yview)
        self.content_frame = tk.Frame(self.content_canvas, bg=c["panel_bg"])

        self.content_frame.bind(
            "<Configure>",
            lambda e: self.content_canvas.configure(scrollregion=self.content_canvas.bbox("all"))
        )

        self.content_canvas_window = self.content_canvas.create_window((0, 0), window=self.content_frame, anchor="nw")
        self.content_canvas.configure(yscrollcommand=scrollbar.set)
        self.content_canvas.bind("<Configure>", lambda e: self.content_canvas.itemconfig(self.content_canvas_window, width=e.width))

        self.content_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.content_canvas.bind_all("<MouseWheel>", lambda e: self.content_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    def _clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def _show_tab(self, tab_id):
        self.current_tab = tab_id
        self._refresh_tab_bar_colors()
        self.content_frame.configure(bg=self.colors["panel_bg"])
        self._clear_content()

        if tab_id == "dashboard":
            self._build_dashboard_tab()
        elif tab_id == "sorter":
            self._build_sorter_tab()
        elif tab_id == "extractor":
            self._build_extractor_tab()
        elif tab_id == "scraper":
            self._build_scraper_tab()

    # -------------------- HELPER: CARD --------------------
    def _make_card(self, parent, title=None):
        c = self.colors
        card = tk.Frame(parent, bg=c["card_bg"], padx=16, pady=14,
                         highlightbackground=c["border"], highlightthickness=1)
        if title:
            tk.Label(card, text=title, font=self.font_heading, bg=c["card_bg"],
                      fg=c["text_primary"]).pack(anchor="w", pady=(0, 10))
        return card

    def _make_button(self, parent, text, command, primary=True):
        c = self.colors
        bg = c["accent_2"] if primary else c["input_bg"]
        fg = "#ffffff" if primary else c["text_primary"]
        btn = tk.Label(parent, text=text, font=self.font_body, bg=bg, fg=fg,
                        padx=16, pady=9, cursor="hand2")
        btn.bind("<Button-1>", lambda e: command())
        btn.bind("<Enter>", lambda e: btn.config(bg=c["button_hover"]))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    # TAB 1: DASHBOARD
    def _build_dashboard_tab(self):
        c = self.colors
        wrapper = tk.Frame(self.content_frame, bg=c["panel_bg"], padx=24, pady=20)
        wrapper.pack(fill="both", expand=True)

        tk.Label(wrapper, text="Welcome to Cortex", font=self.font_heading,
                 bg=c["panel_bg"], fg=c["text_primary"]).pack(anchor="w")
        tk.Label(wrapper, text="Your all-in-one OS automation toolkit — sort files, extract data, and scrape the web.",
                 font=self.font_body, bg=c["panel_bg"], fg=c["text_secondary"]).pack(anchor="w", pady=(2, 20))

        # Stats cards row
        stats_row = tk.Frame(wrapper, bg=c["panel_bg"])
        stats_row.pack(fill="x", pady=(0, 20))

        stat_items = [
            ("📁", str(self.stats["files_sorted"]), "Files Sorted"),
            ("🗜", str(self.stats["logs_compressed"]), "Logs Compressed"),
            ("🔍", str(self.stats["extractions_run"]), "Extractions Run"),
            ("🌐", str(self.stats["scrapes_run"]), "Scrapes Run"),
        ]
        for icon, value, label in stat_items:
            card = self._make_card(stats_row)
            card.pack(side="left", fill="both", expand=True, padx=6)
            tk.Label(card, text=icon, font=("Segoe UI Emoji", 20), bg=c["card_bg"]).pack()
            tk.Label(card, text=value, font=("Segoe UI", 18, "bold"), bg=c["card_bg"],
                     fg=c["accent"]).pack()
            tk.Label(card, text=label, font=self.font_small, bg=c["card_bg"],
                     fg=c["text_secondary"]).pack()

        # Quick actions
        quick_card = self._make_card(wrapper, "Quick Actions")
        quick_card.pack(fill="x", pady=(0, 16))
        btn_row = tk.Frame(quick_card, bg=c["card_bg"])
        btn_row.pack(anchor="w")
        self._make_button(btn_row, "📁 Sort Files", lambda: self._show_tab("sorter")).pack(side="left", padx=(0, 8))
        self._make_button(btn_row, "🔍 Extract Data", lambda: self._show_tab("extractor"), primary=False).pack(side="left", padx=(0, 8))
        self._make_button(btn_row, "🌐 Scrape a Page", lambda: self._show_tab("scraper"), primary=False).pack(side="left")

        # About card
        about_card = self._make_card(wrapper, "About This Tool")
        about_card.pack(fill="both", expand=True)
        about_text = (
            "Cortex combines three automation utilities in one unified app:\n\n"
            "• File Sorter — categorizes files by type, with a safe dry-run preview,\n"
            "  and compresses log files into a timestamped zip archive with a\n"
            "  desktop notification when done.\n"
            "• Regex Extractor — pulls emails, phone numbers, URLs, dates, and more\n"
            "  out of any block of text using regular expressions.\n"
            "• Web Scraper — fetches a webpage and extracts targeted elements\n"
            "  (links, headings, images, or a custom CSS selector) using\n"
            "  requests + BeautifulSoup."
        )
        tk.Label(about_card, text=about_text, font=self.font_body, bg=c["card_bg"],
                 fg=c["text_secondary"], justify="left").pack(anchor="w", pady=(6, 0))

    def _refresh_dashboard_if_active(self):
        if self.current_tab == "dashboard":
            self._show_tab("dashboard")

    # TAB 2: FILE SORTER
    def _build_sorter_tab(self):
        c = self.colors
        wrapper = tk.Frame(self.content_frame, bg=c["panel_bg"], padx=24, pady=20)
        wrapper.pack(fill="both", expand=True)

        tk.Label(wrapper, text="File Sorter & Log Archiver", font=self.font_heading,
                 bg=c["panel_bg"], fg=c["text_primary"]).pack(anchor="w", pady=(0, 4))
        tk.Label(wrapper, text="Select a folder, preview the sort plan, then organize it safely.",
                 font=self.font_body, bg=c["panel_bg"], fg=c["text_secondary"]).pack(anchor="w", pady=(0, 16))

        # Directory picker row
        picker_card = self._make_card(wrapper)
        picker_card.pack(fill="x", pady=(0, 14))
        picker_row = tk.Frame(picker_card, bg=c["card_bg"])
        picker_row.pack(fill="x")

        self.sorter_dir_var = tk.StringVar(value="No folder selected")
        tk.Label(picker_row, textvariable=self.sorter_dir_var, font=self.font_body,
                 bg=c["input_bg"], fg=c["text_primary"], anchor="w", padx=10, pady=8).pack(
            side="left", fill="x", expand=True, padx=(0, 8))
        self._make_button(picker_row, "Browse", self._browse_sort_directory, primary=False).pack(side="left")

        # Action buttons row
        action_row = tk.Frame(picker_card, bg=c["card_bg"])
        action_row.pack(fill="x", pady=(12, 0))
        self._make_button(action_row, "👁 Preview (Dry Run)", self._preview_sort, primary=False).pack(side="left", padx=(0, 8))
        self._make_button(action_row, "📁 Sort Now", self._run_sort).pack(side="left", padx=(0, 8))
        self._make_button(action_row, "🗜 Compress Logs", self._run_compress_logs, primary=False).pack(side="left")

        # Progress bar
        self.sorter_progress_canvas = tk.Canvas(wrapper, height=8, bg=c["input_bg"], highlightthickness=0)
        self.sorter_progress_canvas.pack(fill="x", pady=(14, 4))

        # Activity log
        log_card = self._make_card(wrapper, "Activity Log")
        log_card.pack(fill="both", expand=True)
        self.sorter_log = scrolledtext.ScrolledText(
            log_card, height=10, bg=c["input_bg"], fg=c["text_primary"],
            font=("Consolas", 9), relief="flat", wrap="word"
        )
        self.sorter_log.pack(fill="both", expand=True)
        self.sorter_log.insert("end", "Ready. Select a folder to begin.\n")
        self.sorter_log.configure(state="disabled")

    def _log_to_sorter(self, message):
        self.sorter_log.configure(state="normal")
        self.sorter_log.insert("end", f"{message}\n")
        self.sorter_log.see("end")
        self.sorter_log.configure(state="disabled")

    def _update_sorter_progress(self, current, total):
        self.sorter_progress_canvas.delete("all")
        width = self.sorter_progress_canvas.winfo_width() or 400
        ratio = current / total if total else 0
        self.sorter_progress_canvas.create_rectangle(0, 0, width * ratio, 8,
                                                       fill=self.colors["accent_2"], outline="")

    def _browse_sort_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.sorter_dir_var.set(directory)
            self.last_sort_directory = directory
            self._log_to_sorter(f"Selected folder: {directory}")

    def _preview_sort(self):
        if not self.last_sort_directory:
            messagebox.showwarning("Cortex", "Please select a folder first.")
            return
        plan = scan_directory(self.last_sort_directory)
        if not plan:
            self._log_to_sorter("No files found in this folder.")
            return
        self._log_to_sorter("--- Dry Run Preview (nothing moved yet) ---")
        for category, files in plan.items():
            self._log_to_sorter(f"  {category}/ ← {len(files)} file(s): {', '.join(files[:5])}" +
                                 (" ..." if len(files) > 5 else ""))
        self._log_to_sorter("--- End of preview ---")

    def _run_sort(self):
        if not self.last_sort_directory:
            messagebox.showwarning("Cortex", "Please select a folder first.")
            return
        self._log_to_sorter("Sorting started...")
        thread = threading.Thread(target=self._sort_worker, args=(self.last_sort_directory,))
        thread.daemon = True
        thread.start()

    def _sort_worker(self, directory):
        def progress_callback(current, total, message):
            self.root.after(0, self._log_to_sorter, f"  {message}")
            self.root.after(0, self._update_sorter_progress, current, total)

        summary = sort_files(directory, progress_callback=progress_callback)
        self.root.after(0, self._sort_complete, summary)

    def _sort_complete(self, summary):
        moved_count = len(summary["moved"])
        self.stats["files_sorted"] += moved_count
        self._log_to_sorter(f"Done. {moved_count} file(s) sorted, {len(summary['errors'])} error(s).")
        if summary["errors"]:
            for err in summary["errors"]:
                self._log_to_sorter(f"  ERROR: {err}")
        send_notification("Cortex", f"File sorting complete — {moved_count} files organized.")
        self._refresh_dashboard_if_active()

    def _run_compress_logs(self):
        if not self.last_sort_directory:
            messagebox.showwarning("Cortex", "Please select a folder first.")
            return
        self._log_to_sorter("Compressing log files...")
        thread = threading.Thread(target=self._compress_worker, args=(self.last_sort_directory,))
        thread.daemon = True
        thread.start()

    def _compress_worker(self, directory):
        def progress_callback(current, total, message):
            self.root.after(0, self._log_to_sorter, f"  {message}")
            self.root.after(0, self._update_sorter_progress, current, total)

        result = compress_logs(directory, progress_callback=progress_callback)
        self.root.after(0, self._compress_complete, result)

    def _compress_complete(self, result):
        if result["archive"]:
            self.stats["logs_compressed"] += len(result["compressed_files"])
            self._log_to_sorter(f"Archive created: {result['archive']}")
            self._log_to_sorter(f"Compressed {len(result['compressed_files'])} log file(s).")
            send_notification("Cortex", f"Log compression complete — {len(result['compressed_files'])} files archived.")
        else:
            self._log_to_sorter(f"No archive created. {'; '.join(result['errors'])}")
        self._refresh_dashboard_if_active()

    # TAB 3: REGEX EXTRACTOR
    def _build_extractor_tab(self):
        c = self.colors
        wrapper = tk.Frame(self.content_frame, bg=c["panel_bg"], padx=24, pady=20)
        wrapper.pack(fill="both", expand=True)

        tk.Label(wrapper, text="Regex Text Extractor", font=self.font_heading,
                 bg=c["panel_bg"], fg=c["text_primary"]).pack(anchor="w", pady=(0, 4))
        tk.Label(wrapper, text="Paste text or load a file, choose a pattern, and extract matches.",
                 font=self.font_body, bg=c["panel_bg"], fg=c["text_secondary"]).pack(anchor="w", pady=(0, 16))

        # Two-column layout
        columns = tk.Frame(wrapper, bg=c["panel_bg"])
        columns.pack(fill="both", expand=True)

        # Left: input
        left_card = self._make_card(columns, "Input Text")
        left_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

        self.extractor_input = scrolledtext.ScrolledText(
            left_card, height=14, bg=c["input_bg"], fg=c["text_primary"],
            font=("Consolas", 9), relief="flat", wrap="word"
        )
        self.extractor_input.pack(fill="both", expand=True, pady=(0, 8))

        load_row = tk.Frame(left_card, bg=c["card_bg"])
        load_row.pack(fill="x")
        self._make_button(load_row, "📂 Load .txt File", self._load_extractor_file, primary=False).pack(side="left")

        # Right: controls + results
        right_card = self._make_card(columns, "Pattern & Results")
        right_card.pack(side="left", fill="both", expand=True, padx=(8, 0))

        pattern_row = tk.Frame(right_card, bg=c["card_bg"])
        pattern_row.pack(fill="x", pady=(0, 8))
        tk.Label(pattern_row, text="Pattern:", font=self.font_body, bg=c["card_bg"],
                 fg=c["text_secondary"]).pack(side="left", padx=(0, 8))

        self.pattern_var = tk.StringVar(value="Emails")
        pattern_options = list(PATTERNS.keys()) + ["Custom"]
        pattern_menu = tk.OptionMenu(pattern_row, self.pattern_var, *pattern_options,
                                      command=self._on_pattern_change)
        pattern_menu.configure(bg=c["input_bg"], fg=c["text_primary"], relief="flat",
                                highlightthickness=0)
        pattern_menu.pack(side="left")

        self.custom_pattern_entry = tk.Entry(right_card, font=("Consolas", 9), bg=c["input_bg"],
                                              fg=c["text_primary"], relief="flat")
        self.custom_pattern_entry.insert(0, "Enter custom regex here...")
        self.custom_pattern_entry.configure(state="disabled")
        self.custom_pattern_entry.pack(fill="x", pady=(0, 8), ipady=6)

        self._make_button(right_card, "🔍 Extract", self._run_extraction).pack(anchor="w", pady=(0, 10))

        self.extractor_results = tk.Listbox(right_card, bg=c["input_bg"], fg=c["text_primary"],
                                             font=("Consolas", 9), relief="flat", selectbackground=c["accent_2"])
        self.extractor_results.pack(fill="both", expand=True, pady=(0, 8))

        result_actions = tk.Frame(right_card, bg=c["card_bg"])
        result_actions.pack(fill="x")
        self.extractor_count_label = tk.Label(result_actions, text="0 matches", font=self.font_small,
                                               bg=c["card_bg"], fg=c["text_secondary"])
        self.extractor_count_label.pack(side="left")
        self._make_button(result_actions, "💾 Export", self._export_extractor_results, primary=False).pack(side="right")

    def _on_pattern_change(self, value):
        if value == "Custom":
            self.custom_pattern_entry.configure(state="normal")
            self.custom_pattern_entry.delete(0, tk.END)
        else:
            self.custom_pattern_entry.delete(0, tk.END)
            self.custom_pattern_entry.insert(0, "Enter custom regex here...")
            self.custom_pattern_entry.configure(state="disabled")

    def _load_extractor_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                self.extractor_input.delete("1.0", tk.END)
                self.extractor_input.insert("1.0", content)
            except Exception as e:
                messagebox.showerror("Cortex", f"Could not load file: {e}")

    def _run_extraction(self):
        text = self.extractor_input.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Cortex", "Please enter or load some text first.")
            return

        pattern_name = self.pattern_var.get()
        custom_pattern = None
        if pattern_name == "Custom":
            custom_pattern = self.custom_pattern_entry.get().strip()

        result = extract(text, pattern_name, custom_pattern)

        self.extractor_results.delete(0, tk.END)
        if result["error"]:
            messagebox.showerror("Cortex", result["error"])
            return

        for match in result["matches"]:
            self.extractor_results.insert(tk.END, match)

        self.extractor_count_label.configure(text=f"{result['count']} matches")
        self.stats["extractions_run"] += 1
        self._refresh_dashboard_if_active()

    def _export_extractor_results(self):
        if self.extractor_results.size() == 0:
            messagebox.showinfo("Cortex", "No results to export yet.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt")],
            initialfile=f"Cortex_Extraction_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                for i in range(self.extractor_results.size()):
                    f.write(self.extractor_results.get(i) + "\n")
            messagebox.showinfo("Cortex", "Results exported successfully!")
        except Exception as e:
            messagebox.showerror("Cortex", f"Export failed: {e}")

    # TAB 4: WEB SCRAPER
    def _build_scraper_tab(self):
        c = self.colors
        wrapper = tk.Frame(self.content_frame, bg=c["panel_bg"], padx=24, pady=20)
        wrapper.pack(fill="both", expand=True)

        tk.Label(wrapper, text="Targeted Web Scraper", font=self.font_heading,
                 bg=c["panel_bg"], fg=c["text_primary"]).pack(anchor="w", pady=(0, 4))
        tk.Label(wrapper, text="Enter a URL and pick what you want to extract from the page.",
                 font=self.font_body, bg=c["panel_bg"], fg=c["text_secondary"]).pack(anchor="w", pady=(0, 16))

        # URL input card
        url_card = self._make_card(wrapper)
        url_card.pack(fill="x", pady=(0, 14))

        url_row = tk.Frame(url_card, bg=c["card_bg"])
        url_row.pack(fill="x", pady=(0, 10))
        self.scraper_url_entry = tk.Entry(url_row, font=self.font_body, bg=c["input_bg"],
                                           fg=c["text_primary"], relief="flat")
        self.scraper_url_entry.insert(0, "https://")
        self.scraper_url_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))

        target_row = tk.Frame(url_card, bg=c["card_bg"])
        target_row.pack(fill="x")
        tk.Label(target_row, text="Extract:", font=self.font_body, bg=c["card_bg"],
                 fg=c["text_secondary"]).pack(side="left", padx=(0, 8))

        self.scraper_target_var = tk.StringVar(value="Headings")
        target_options = ["Links", "Headings", "Images", "Paragraphs", "Custom"]
        target_menu = tk.OptionMenu(target_row, self.scraper_target_var, *target_options,
                                     command=self._on_scraper_target_change)
        target_menu.configure(bg=c["input_bg"], fg=c["text_primary"], relief="flat", highlightthickness=0)
        target_menu.pack(side="left", padx=(0, 12))

        self.scraper_custom_entry = tk.Entry(target_row, font=("Consolas", 9), bg=c["input_bg"],
                                              fg=c["text_primary"], relief="flat", width=20)
        self.scraper_custom_entry.insert(0, "CSS selector")
        self.scraper_custom_entry.configure(state="disabled")
        self.scraper_custom_entry.pack(side="left", ipady=4, padx=(0, 12))

        self._make_button(target_row, "🌐 Scrape", self._run_scrape).pack(side="left")

        # Results
        results_card = self._make_card(wrapper, "Results")
        results_card.pack(fill="both", expand=True)

        self.scraper_results = tk.Listbox(results_card, bg=c["input_bg"], fg=c["text_primary"],
                                           font=("Consolas", 9), relief="flat", selectbackground=c["accent_2"])
        self.scraper_results.pack(fill="both", expand=True, pady=(0, 8))

        result_actions = tk.Frame(results_card, bg=c["card_bg"])
        result_actions.pack(fill="x")
        self.scraper_count_label = tk.Label(result_actions, text="0 results", font=self.font_small,
                                             bg=c["card_bg"], fg=c["text_secondary"])
        self.scraper_count_label.pack(side="left")
        self._make_button(result_actions, "💾 Export", self._export_scraper_results, primary=False).pack(side="right")

    def _on_scraper_target_change(self, value):
        if value == "Custom":
            self.scraper_custom_entry.configure(state="normal")
            self.scraper_custom_entry.delete(0, tk.END)
        else:
            self.scraper_custom_entry.delete(0, tk.END)
            self.scraper_custom_entry.insert(0, "CSS selector")
            self.scraper_custom_entry.configure(state="disabled")

    def _run_scrape(self):
        url = self.scraper_url_entry.get().strip()
        if not url or url == "https://":
            messagebox.showwarning("Cortex", "Please enter a URL first.")
            return

        target = self.scraper_target_var.get()
        custom_selector = self.scraper_custom_entry.get().strip() if target == "Custom" else None

        self.scraper_results.delete(0, tk.END)
        self.scraper_results.insert(tk.END, "Loading...")

        thread = threading.Thread(target=self._scrape_worker, args=(url, target, custom_selector))
        thread.daemon = True
        thread.start()

    def _scrape_worker(self, url, target, custom_selector):
        result = scrape(url, target, custom_selector)
        self.root.after(0, self._scrape_complete, result)

    def _scrape_complete(self, result):
        self.scraper_results.delete(0, tk.END)
        if result["error"]:
            messagebox.showerror("Cortex", result["error"])
            return
        for item in result["results"]:
            self.scraper_results.insert(tk.END, item)
        self.scraper_count_label.configure(text=f"{result['count']} results")
        self.stats["scrapes_run"] += 1
        self._refresh_dashboard_if_active()

    def _export_scraper_results(self):
        if self.scraper_results.size() == 0:
            messagebox.showinfo("Cortex", "No results to export yet.")
            return
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt")],
            initialfile=f"Cortex_Scrape_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                for i in range(self.scraper_results.size()):
                    f.write(self.scraper_results.get(i) + "\n")
            messagebox.showinfo("Cortex", "Results exported successfully!")
        except Exception as e:
            messagebox.showerror("Cortex", f"Export failed: {e}")


# ENTRY POINT
def main():
    root = tk.Tk()
    app = CortexApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
