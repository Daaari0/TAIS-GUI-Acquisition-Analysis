# -*- coding: utf-8 -*-
"""
Created on Sat Jan  3 13:10:29 2026

@author: dario
"""
# utils\tooltip.py


import customtkinter as ctk

class Tooltip:
    """Creates a delayed tooltip that reveals 
    the button’s meaning when hovered."""

    def __init__(self, widget, text, delay=400, x_offset=-40, y_offset=6):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.x_offset = x_offset
        self.y_offset = y_offset

        self.tooltip_window = None
        self.after_id = None

        widget.bind("<Enter>", self.schedule)
        widget.bind("<Leave>", self.hide)
        widget.bind("<Motion>", self._check_bounds)

    def schedule(self, event=None):
        # Cancel any previously scheduled show
        if self.after_id:
            self.widget.after_cancel(self.after_id)
        self.after_id = self.widget.after(self.delay, self.show)

    def show(self):
        # Safety: widget destroyed or empty text
        if self.tooltip_window or not self.widget.winfo_exists() or not self.text:
            return

        # Position BELOW the widget (toolbar-friendly)
        x = self.widget.winfo_rootx() + self.widget.winfo_width() // 2 + self.x_offset
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + self.y_offset

        self.tooltip_window = tw = ctk.CTkToplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.geometry(f"+{x}+{y}")

        # Theme-aware colors
        label = ctk.CTkLabel(
            tw,
            text=self.text,
            fg_color=("gray20", "gray70"),
            text_color=("white", "black"),
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        )
        label.pack(ipadx=6, ipady=3)

        # Fade-in animation
        tw.attributes("-alpha", 0.0)
        self._fade_in(tw)

    def _fade_in(self, window, alpha=0.0):
        alpha += 0.1
        if alpha >= 1.0:
            window.attributes("-alpha", 1.0)
            return
        window.attributes("-alpha", alpha)
        window.after(20, lambda: self._fade_in(window, alpha))

    def hide(self, event=None):
        # Cancel scheduled show
        if self.after_id:
            self.widget.after_cancel(self.after_id)
            self.after_id = None

        # Destroy tooltip if exists
        if self.tooltip_window:
            if self.tooltip_window.winfo_exists():
                self.tooltip_window.destroy()
            self.tooltip_window = None

    def _check_bounds(self, event):
        # If widget destroyed, stop everything
        if not self.widget.winfo_exists():
            self.hide()
            return

        x, y = event.x, event.y
        if not (0 <= x <= self.widget.winfo_width() and 0 <= y <= self.widget.winfo_height()):
            self.hide()