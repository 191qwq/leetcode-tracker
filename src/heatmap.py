"""Heatmap widget - GitHub-style contribution heatmap for LeetCode submissions."""

import tkinter as tk
from datetime import datetime, timedelta
from typing import Optional


COLOR_LEVELS = {
    0: "#161b22",
    1: "#0e4429",
    2: "#006d32",
    3: "#26a641",
    4: "#39d353",
}

MONTH_LABELS = ["1\u6708", "2\u6708", "3\u6708", "4\u6708", "5\u6708", "6\u6708",
                "7\u6708", "8\u6708", "9\u6708", "10\u6708", "11\u6708", "12\u6708"]
DAY_LABELS = ["\u4e00", "", "\u4e09", "", "\u4e94", "", "\u65e5"]


def _level(count: int) -> int:
    if count == 0:
        return 0
    elif count == 1:
        return 1
    elif count <= 3:
        return 2
    elif count <= 6:
        return 3
    else:
        return 4


class HeatmapWidget(tk.Canvas):
    CELL_SIZE = 13
    CELL_GAP = 3
    LEFT_MARGIN = 36
    TOP_MARGIN = 20

    def __init__(self, parent, calendar_data: Optional[dict] = None, **kwargs):
        super().__init__(parent, **kwargs)
        self.calendar = calendar_data or {}
        self._tooltip_win = None
        self._rect_map = {}
        self.draw()

    def update_data(self, calendar_data: dict):
        self.calendar = calendar_data
        self.draw()

    def draw(self):
        self.delete("all")
        self._rect_map.clear()
        today = datetime.now().date()
        start = today - timedelta(days=364)
        start = start - timedelta(days=(start.weekday() + 1) % 7)
        cell = self.CELL_SIZE
        gap = self.CELL_GAP
        step = cell + gap
        lm = self.LEFT_MARGIN
        tm = self.TOP_MARGIN
        current_month = -1
        col = 0
        d = start
        while d <= today:
            if d.month != current_month:
                current_month = d.month
                x = lm + col * step
                self.create_text(x, tm - 6, text=MONTH_LABELS[current_month - 1],
                                 anchor="w", fill="#8b949e", font=("Microsoft YaHei UI", 9))
            d += timedelta(days=7)
            col += 1
        for i, label in enumerate(DAY_LABELS):
            if label:
                y = tm + i * step + cell / 2
                self.create_text(lm - 4, y, text=label, anchor="e",
                                 fill="#8b949e", font=("Microsoft YaHei UI", 9))
        total_cols = col
        d = start
        for col_idx in range(total_cols):
            for row_idx in range(7):
                date_str = d.strftime("%Y-%m-%d")
                if d > today:
                    break
                count = self.calendar.get(date_str, 0)
                level = _level(count)
                color = COLOR_LEVELS[level]
                x1 = lm + col_idx * step
                y1 = tm + row_idx * step
                x2 = x1 + cell
                y2 = y1 + cell
                rid = self.create_rectangle(x1, y1, x2, y2, fill=color, outline="#0d1117",
                                            width=1, tags="cell")
                self._rect_map[rid] = (date_str, count)
                d += timedelta(days=1)
            if d > today:
                break
        self.tag_bind("cell", "<Enter>", self._on_enter)
        self.tag_bind("cell", "<Leave>", self._on_leave)
        width = lm + total_cols * step + 10
        height = tm + 7 * step + 10
        self.configure(width=width, height=height)

    def _on_enter(self, event):
        rid = self.find_closest(event.x, event.y)[0]
        if rid in self._rect_map:
            date_str, count = self._rect_map[rid]
            text = f"{date_str}: {count} \u9053\u9898" if count else f"{date_str}: \u65e0\u63d0\u4ea4"
            self._show_tooltip(event, text)

    def _on_leave(self, _event):
        self._hide_tooltip()

    def _show_tooltip(self, event, text: str):
        self._hide_tooltip()
        tw = tk.Toplevel(self)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{event.x_root + 12}+{event.y_root + 8}")
        label = tk.Label(tw, text=text, background="#1f2937", foreground="#e5e7eb",
                         font=("Microsoft YaHei UI", 10), padx=6, pady=3)
        label.pack()
        self._tooltip_win = tw

    def _hide_tooltip(self):
        if self._tooltip_win:
            self._tooltip_win.destroy()
            self._tooltip_win = None