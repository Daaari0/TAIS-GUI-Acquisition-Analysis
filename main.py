# -*- coding: utf-8 -*-
"""
Created on Fri Dec  5 15:59:18 2025

@author: Dario

# `main.py`
- Entry point
- Initializes `TAISDashboard` and starts the GUI loop
"""
# .\main.py


# Started working on this project on Sat Nov 22 22:03:18 2025
import customtkinter as ctk
from dashboard import TAISDashboard


if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # Create the GUI
    app = TAISDashboard()
    app.title("TAIS - Transient Absorption Imaging System")

    # Default restore size
    app.geometry("1000x700")

    # Set geometry automatically to full screen
    screen_width = app.winfo_screenwidth()
    screen_height = app.winfo_screenheight()
    app.geometry(f"{screen_width}x{screen_height}+0+0")

    try:
        # Run the app until closure or crash
        app.mainloop()
    except Exception as e:
        print(f"TAIS crashed: {e}")