# -*- coding: utf-8 -*-
"""
Created on Sat Dec  6 14:00:32 2025

@author: Dario
"""
# utils\functionality_manager.py


import time

            
def freeze_panel(frame, skip_widgets=None):
    if skip_widgets is None:
        skip_widgets = []

    for child in frame.winfo_children():

        if child in skip_widgets:
            continue

        # Recurse into containers
        if hasattr(child, "winfo_children") and child.winfo_children():
            freeze_panel(child, skip_widgets)

        # Disable widgets that support "state"
        try:
            child.configure(state="disabled")
        except:
            pass

        # Disable CTk widgets that use "fg_color"-trick and Remove mouse binding
        try:
            if hasattr(child, "configure") and "state" not in child.configure():
                child.configure(fg_color="gray", hover_color="gray")
                child.unbind("<Button-1>")
        except:
            pass
            

def unfreeze_panel(frame, skip_widgets=None):
    if skip_widgets is None:
        skip_widgets = []

    for child in frame.winfo_children():

        # Skip specific widgets
        if child in skip_widgets:
            continue

        # Recurse into containers
        if hasattr(child, "winfo_children") and child.winfo_children():
            unfreeze_panel(child, skip_widgets)

        # Re-enable widgets that support "state"
        try:
            child.configure(state="normal")
        except:
            pass

        # Restore CTk widgets that were visually disabled
        try:
            cfg = child.configure()

            # If widget has fg_color and hover_color, restore defaults and  mouse binding
            if "fg_color" in cfg:
                default_fg = cfg["fg_color"][2]  # default value
                child.configure(fg_color=default_fg)

            if "hover_color" in cfg:
                default_hover = cfg["hover_color"][2]
                child.configure(hover_color=default_hover)

            # Rebind click events if they were removed
            if hasattr(child, "bind"):
                child.bind("<Button-1>", child._on_click) if hasattr(child, "_on_click") else None

        except:
            pass
        
def update_status(app, panel, message, tag="normal", delay_ms=1000):
    """
     Show a new message in the status textbox, replacing old text.
     Pauses briefly so the user can read it.
    
     Tags:
     normal : light gray
     error  : red
     success: green
     warning: orange
     """

    app.status_box[panel].configure(state="normal")
    app.status_box[panel].delete("1.0", "end")        # clear previous text
    app.status_box[panel].insert("end", message, tag)

    app.status_box[panel].see("end")
    app.status_box[panel].configure(state="disabled")

    # Non-blocking GUI-friendly delay
    app.update_idletasks()
    time.sleep(delay_ms / 800.0)
    
    