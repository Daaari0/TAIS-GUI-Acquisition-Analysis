# -*- coding: utf-8 -*-
"""
Created on Tue Dec 23 13:02:49 2025

@author: dario
"""
# utils\widget.py

import customtkinter as ctk

def build_numeric_input(parent, var, step=0.005, width=60):
    """
    Creates a numeric entry with ▲ ▼ buttons.
    parent : frame to place the widget in
    var    : a Tk variable (StringVar or DoubleVar)
    step   : increment/decrement step
    width  : entry width
    """
    import customtkinter as ctk

    frame = ctk.CTkFrame(parent, fg_color="transparent")
    
    entry = ctk.CTkEntry(frame, textvariable=var, width=width)
    entry.pack(side="left", padx=(0, 5))

    def inc():
        try:
            v = float(var.get())
            var.set(round(v + step, 5))
        except ValueError:
            pass

    def dec():
        try:
            v = float(var.get())
            var.set(round(v - step, 5))
        except ValueError:
            pass

    up_btn = ctk.CTkButton(frame, text="▲", width=25, height=20, command=inc)
    up_btn.pack(side="left", padx=1)
    down_btn = ctk.CTkButton(frame, text="▼", width=25, height=20, command=dec)
    down_btn.pack(side="left", padx=1)
    
    inputs = [entry, up_btn, down_btn]
    return frame, inputs


def create_channel_widget(app, parent, row, col, trigger=False):
    if trigger:
        label= 'Trigger Channel'
        channel_vars_key = 'trigger_channel'
        toggle_vars_key = "trigger_enabled"
        
    else:
        label= 'Signal Channel'
        channel_vars_key = 'signal_channel'
        toggle_vars_key = "signal_enabled"           
    
    # Label
    ctk.CTkLabel(
        parent,
        text=label
    ).grid(row=row, column=col, sticky="w", padx=7, pady=4)

    # Frame to hold dropdown + toggle
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    # Compact dropdown
    dropdown = ctk.CTkOptionMenu(
        frame,
        values=["CHAN1", "CHAN2", "CHAN3", "CHAN4"],
        variable=app.scope_vars[channel_vars_key],
        width=90   # Specific size 
    )
    dropdown.grid(row=0, column=0, padx=(0, 10))

    # Toggle switch
    toggle={}
    toggle[channel_vars_key] = ctk.CTkSwitch(
        frame,
        text="",
        variable=app.scope_vars[toggle_vars_key] 
    )
    toggle[channel_vars_key] .grid(row=0, column=1)

    return row 