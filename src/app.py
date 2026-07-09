"""Main application window for LeetCode Tracker."""

import json
import os
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional

import tkinter as tk
from tkinter import ttk, messagebox

from src.api_client import LeetCodeClient
from src.heatmap import HeatmapWidget

BG = "#0d1117"
BG_SECONDARY = "#161b22"
FG = "#e5e7eb"
FG_DIM = "#8b949e"
ACCENT = "#39d353"
ACCENT_BLUE = "#58a6ff"
BORDER = "#30363d"


class LeetCodeTrackerApp:
    CONFIG_DIR = Path.home() / ".leetcode-tracker"
    CONFIG_FILE = CONFIG_DIR / "config.json"
    CACHE_FILE = CONFIG_DIR / "cache.json"

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("LeetCode \u5237\u9898\u8ffd\u8e2a\u5668")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.root.minsize(880, 560)
        try:
            self.root.iconbitmap(default="")
        except tk.TclError:
            pass
        self.config = self._load_config()
        self.calendar_data = {}
        self.client = None
        self._build_ui()
        self._apply_theme()
        if self.config.get("username"):
            self._refresh_data()

    def run(self):
        self.root.mainloop()

    def _build_ui(self):
        top = tk.Frame(self.root, bg=BG_SECONDARY, pady=8, padx=12)
        top.pack(fill="x")

        tk.Label(top, text="\u529b\u6263\u7528\u6237\u540d:", bg=BG_SECONDARY, fg=FG,
                 font=("Microsoft YaHei UI", 11)).pack(side="left")

        self.username_var = tk.StringVar(value=self.config.get("username", ""))
        self.username_entry = tk.Entry(top, textvariable=self.username_var, width=18,
                                       font=("Microsoft YaHei UI", 11), bg=BG, fg=FG,
                                       insertbackground=FG, relief="flat",
                                       highlightthickness=1, highlightcolor=ACCENT_BLUE,
                                       highlightbackground=BORDER)
        self.username_entry.pack(side="left", padx=(6, 12))

        self.use_cn_var = tk.BooleanVar(value=self.config.get("use_cn", True))
        self.cn_check = tk.Checkbutton(top, text="\u529b\u6263\u4e2d\u56fd", variable=self.use_cn_var,
                                        bg=BG_SECONDARY, fg=FG, selectcolor=BG,
                                        activebackground=BG_SECONDARY, activeforeground=FG,
                                        font=("Microsoft YaHei UI", 10))
        self.cn_check.pack(side="left", padx=(0, 12))

        self.refresh_btn = tk.Button(top, text="\U0001f504 \u5237\u65b0\u6570\u636e", command=self._on_refresh,
                                     bg=ACCENT_BLUE, fg="#ffffff", relief="flat",
                                     font=("Microsoft YaHei UI", 10, "bold"),
                                     padx=12, pady=2, cursor="hand2")
        self.refresh_btn.pack(side="left")

        # Stats bar
        stats = tk.Frame(self.root, bg=BG_SECONDARY, pady=6, padx=12)
        stats.pack(fill="x", pady=(1, 0))

        self.stats_labels = {}
        for key, label in [("total", "\u5df2\u89e3\u9898"), ("streak", "\u8fde\u7eed\u5929\u6570"), ("today", "\u4eca\u65e5")]:
            frame = tk.Frame(stats, bg=BG_SECONDARY)
            frame.pack(side="left", padx=(0, 24))
            tk.Label(frame, text=label, bg=BG_SECONDARY, fg=FG_DIM,
                     font=("Microsoft YaHei UI", 9)).pack(side="left", padx=(0, 4))
            val_label = tk.Label(frame, text="0", bg=BG_SECONDARY, fg=ACCENT,
                                 font=("Microsoft YaHei UI", 13, "bold"))
            val_label.pack(side="left")
            self.stats_labels[key] = val_label

        tk.Label(stats, text="\u5e74\u4efd:", bg=BG_SECONDARY, fg=FG_DIM,
                 font=("Microsoft YaHei UI", 9)).pack(side="right", padx=(4, 0))
        self.year_var = tk.StringVar(value=str(datetime.now().year))
        self.year_combo = ttk.Combobox(stats, textvariable=self.year_var, width=6,
                                        values=[str(y) for y in range(datetime.now().year, 2014, -1)],
                                        state="readonly")
        self.year_combo.pack(side="right")
        self.year_combo.bind("<<ComboboxSelected>>", lambda _: self._on_year_change())

        # Heatmap area
        heatmap_container = tk.Frame(self.root, bg=BG)
        heatmap_container.pack(fill="both", expand=True, padx=12, pady=(8, 0))

        canvas = tk.Canvas(heatmap_container, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(heatmap_container, orient="horizontal", command=canvas.xview)
        self.heatmap_inner = tk.Frame(canvas, bg=BG)

        self.heatmap_inner.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.heatmap_inner, anchor="nw")
        canvas.configure(xscrollcommand=scrollbar.set)

        canvas.pack(side="top", fill="both", expand=True)
        scrollbar.pack(side="bottom", fill="x")

        self.heatmap = HeatmapWidget(self.heatmap_inner, bg=BG)

        # Recent submissions
        bottom = tk.Frame(self.root, bg=BG_SECONDARY, pady=4, padx=12)
        bottom.pack(fill="x", pady=(1, 0))

        tk.Label(bottom, text="\u6700\u8fd1\u901a\u8fc7\u7684\u9898\u76ee:", bg=BG_SECONDARY, fg=FG_DIM,
                 font=("Microsoft YaHei UI", 9)).pack(side="left")

        self.recent_text = tk.Text(bottom, bg=BG_SECONDARY, fg=FG,
                                    font=("Microsoft YaHei UI", 10), height=5,
                                    wrap="word", relief="flat", borderwidth=0,
                                    state="disabled", cursor="arrow")
        self.recent_text.pack(fill="x", pady=(2, 0))

        # Status bar
        self.status_var = tk.StringVar(value="\u5c31\u7eea")
        status_bar = tk.Label(self.root, textvariable=self.status_var, bg=BG,
                              fg=FG_DIM, font=("Microsoft YaHei UI", 9), anchor="w",
                              padx=12, pady=2)
        status_bar.pack(fill="x", side="bottom")

    def _apply_theme(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCombobox",
                        fieldbackground=BG, background=BG_SECONDARY,
                        foreground=FG, arrowcolor=FG,
                        borderwidth=0, relief="flat")
        style.map("TCombobox",
                  fieldbackground=[("readonly", BG)],
                  foreground=[("readonly", FG)],
                  selectbackground=[("readonly", BG)],
                  selectforeground=[("readonly", FG)])

    def _on_refresh(self):
        username = self.username_var.get().strip()
        if not username:
            messagebox.showwarning("\u63d0\u793a", "\u8bf7\u8f93\u5165\u529b\u6263\u7528\u6237\u540d")
            return
        self._save_config()
        self._refresh_data()

    def _refresh_data(self):
        username = self.username_var.get().strip()
        use_cn = self.use_cn_var.get()
        self.client = LeetCodeClient(username, use_cn=use_cn)
        self.status_var.set("\u6b63\u5728\u83b7\u53d6\u6570\u636e...")
        self.refresh_btn.configure(state="disabled")

        def worker():
            year = int(self.year_var.get()) if self.year_var.get() else None
            cal = self.client.get_calendar(year)
            recent = self.client.get_recent_submissions(limit=10)
            self.root.after(0, lambda: self._update_ui(cal, recent))

        thread = threading.Thread(target=worker, daemon=True)
        thread.start()

    def _on_year_change(self):
        if self.client:
            self._refresh_data()

    def _update_ui(self, cal_data, recent):
        self.calendar_data = cal_data.get("calendar", {})
        self.heatmap.update_data(self.calendar_data)
        total = cal_data.get("total_ac_questions", 0)
        streak = cal_data.get("streak", 0)
        today_str = datetime.now().strftime("%Y-%m-%d")
        today_count = self.calendar_data.get(today_str, 0)
        self.stats_labels["total"].configure(text=str(total))
        self.stats_labels["streak"].configure(text=str(streak))
        self.stats_labels["today"].configure(text=str(today_count))
        self.recent_text.configure(state="normal")
        self.recent_text.delete("1.0", "end")
        if recent:
            for sub in recent:
                line = "  \u2705 " + sub["title"] + "  \u2014  " + sub["date"] + "\n"
                self.recent_text.insert("end", line)
        else:
            self.recent_text.insert("end", "  \u6682\u65e0\u63d0\u4ea4\u8bb0\u5f55")
        self.recent_text.configure(state="disabled")
        self._save_cache(cal_data, recent)
        self.status_var.set("\u66f4\u65b0\u5b8c\u6210 \u2014 " + datetime.now().strftime("%H:%M:%S"))
        self.refresh_btn.configure(state="normal")

    def _load_config(self):
        if self.CONFIG_FILE.exists():
            try:
                return json.loads(self.CONFIG_FILE.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return {}

    def _save_config(self):
        self.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        cfg = {
            "username": self.username_var.get().strip(),
            "use_cn": self.use_cn_var.get(),
        }
        self.CONFIG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")

    def _save_cache(self, cal_data, recent):
        self.CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        cache = {
            "updated_at": datetime.now().isoformat(),
            "calendar": cal_data,
            "recent": recent,
        }
        self.CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
