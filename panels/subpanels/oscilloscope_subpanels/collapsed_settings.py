# -*- coding: utf-8 -*-
"""
Created on Sat Dec 27 18:03:07 2025

@author: dario
"""
# panels\subpanels\oscilloscope_subpanels\collapsed_settings.py


import customtkinter as ctk
from utils.widget import build_numeric_input


def collased_settings(app, frame):
    ''' 
    Create the collapsed settings, but doesnt show them
    '''
    # Side functions to build the theme-related columns
    build_collapsed_settings(app, frame)
    
def build_collapsed_settings(app, parent):
    """
    Build the COLLAPSED SETTINGS inside the shared 3‑column grid.
    """

    row = 0

    # --- helper to place widgets in a specific column ---
    def place(widget, row, col):
        widget.grid(row=row, column=col, sticky="w", padx=7, pady=(5,7))

    # ------------------------------------------------------------
    # Vertical Scale (mV/div)  → COLUMN 0
    # ------------------------------------------------------------
    place(ctk.CTkLabel(parent, text="Vertical Scale (mV/div)"), row, 0)

    millivolt_div_options = ["0.5","1", "2", "5", "10", "20", "50", "100", "200", "500"]


    place(
        ctk.CTkOptionMenu(
            parent,
            values=millivolt_div_options,
            variable=app.scope_vars['vertical_scale_mv']
        ),
        row + 1, 0
    )

    row += 2

    # ------------------------------------------------------------
    # Auto Offset  → COLUMN 0
    # ------------------------------------------------------------
    place(ctk.CTkLabel(parent, text="Auto Offset"), row, 0)


    auto_offset_switch = ctk.CTkSwitch(
        parent,
        text="Enable Auto Offset",
        variable=app.scope_vars['auto_offset']
    )
    place(auto_offset_switch, row + 1, 0)

    # row += 2
    row += 1

    auto_offset_pump_switch = ctk.CTkSwitch(
        parent,
        text="with Pump ON",
        variable=app.scope_vars['auto_offset_pump']
    )
    place(auto_offset_pump_switch, row + 1, 0)

    row += 2

    # ------------------------------------------------------------
    # Manual Offset  → COLUMN 0
    # ------------------------------------------------------------


    off_frame = ctk.CTkFrame(parent, fg_color="transparent")
    place(off_frame, row + 1, 0)

    place(
        ctk.CTkLabel(
            parent,
            text="Manual Offset (mV)",
            anchor="w",
            justify="left"
        ),
        row, 0
    )

    offset_widget, offset_inputs = build_numeric_input(
        parent=off_frame,
        var=app.scope_vars['offset_mv'],
        step=1,
        width=80
    )
    offset_widget.grid(sticky="n")

    def update_offset_state(*args):
        if app.scope_vars['auto_offset'].get():
            auto_offset_pump_switch.configure(state="normal")
            for off_input in offset_inputs:
                off_input.configure(state="disabled")
        else:
            auto_offset_pump_switch.configure(state="disabled")
            for off_input in offset_inputs:
                off_input.configure(state="normal")

    app.scope_vars['auto_offset'].trace("w", update_offset_state)
    update_offset_state()

    # ------------------------------------------------------------
    # Time Scale  → COLUMN 1
    # ------------------------------------------------------------
    row = 0  # reset row for column 1
    place(ctk.CTkLabel(parent, text="Time Scale"), row, 1)

    time_numbers = ["1", "2", "3","4", "5","6","8", "10", "20","40", "50","60","80", "100", "250", "500"]
    time_units = ["ns", "µs", "ms"]


    t_frame = ctk.CTkFrame(parent, fg_color="transparent")
    place(t_frame, row + 1, 1)

    ctk.CTkOptionMenu(
        t_frame,
        values=time_numbers,
        variable=app.scope_vars['time_value'],
        width=70
    ).pack(side="left", padx=(0, 5))

    ctk.CTkOptionMenu(
        t_frame,
        values=time_units,
        variable=app.scope_vars['time_unit'],
        width=70
    ).pack(side="left")

    row += 2

    # ------------------------------------------------------------
    # Number of Averages  → COLUMN 1
    # ------------------------------------------------------------
    place(ctk.CTkLabel(parent, text="Number of Averages"), row, 1)

    averages_options = ["1","10", "100","500", "1'000", "5'000", "10'000", "50'000",
                        "100'000", "500'000", "1'000'000", "10'000'000", "15'000'000"]


    place(
        ctk.CTkOptionMenu(
            parent,
            values=averages_options,
            variable=app.scope_vars['number_of_averages']
        ),
        row + 1, 1
    )

    row += 2



    # ------------------------------------------------------------
    # Laser Repetition Rate  → COLUMN 1
    # ------------------------------------------------------------
    place(ctk.CTkLabel(parent, text="Laser Repetition Rate"), row, 1)

    rep_frame = ctk.CTkFrame(parent, fg_color="transparent")
    place(rep_frame, row + 1, 1)

    rep_numbers = ["0.5", "1", "5", "10", "15", "100"]
    rep_units = ["Hz", "kHz"]

    rep_num_menu = ctk.CTkOptionMenu(
        rep_frame,
        values=rep_numbers,
        variable=app.scope_vars["repetition_value"],
        width=70
    )
    rep_num_menu.pack(side="left", padx=(0, 5))

    rep_unit_menu = ctk.CTkOptionMenu(
        rep_frame,
        values=rep_units,
        variable=app.scope_vars['repetition_unit'],
        width=70
    )
    rep_unit_menu.pack(side="left")

    def update_rep_options(*args):
        if app.scope_vars['repetition_unit'].get() == "kHz":
            rep_num_menu.configure(values=["1", "5", "10"])
            if app.scope_vars["repetition_value"].get() == "100":
                app.scope_vars["repetition_value"].set("10")
        else:
            rep_num_menu.configure(values=rep_numbers)

    app.scope_vars['repetition_unit'].trace("w", update_rep_options)



    # ------------------------------------------------------------
    # Shutters and Display   → COLUMN 2
    # ------------------------------------------------------------
    row=0
    # --- Shutters Selection  
    place(ctk.CTkLabel(parent, text="Shutters"), row, 2)
    
    shutter_menu = ctk.CTkOptionMenu(
        parent,
        values=["Pump Hz", "Probe CW", "Both", "Neither"],
        variable=app.scope_vars["shutters"],   
        width=150
    )
    place(shutter_menu, row + 1, 2)
    
    row += 2
    
    # Fast Segmentation  
    fast_seg_switch = ctk.CTkSwitch(
        parent,
        text="Fast Segmentation",
        variable=app.scope_vars['fast_segmentation'],
    )
    place(fast_seg_switch, row + 1, 2)
    
    row += 2
        
    display_switch = ctk.CTkSwitch(
        parent,
        text="Remote Display",
        variable=app.scope_vars["display"],
        onvalue="ON",
        offvalue="OFF"
    )
    place(display_switch, row + 1, 2)


    row += 2


    # Make all 3 columns expand equally
    parent.grid_columnconfigure(0, weight=1, uniform="col")
    parent.grid_columnconfigure(1, weight=1, uniform="col")
    parent.grid_columnconfigure(2, weight=1, uniform="col")



    return row