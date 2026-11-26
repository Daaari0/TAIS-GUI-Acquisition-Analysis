# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 14:09:30 2025

@author: dario
"""
# panels\subpanels\oscilloscope_subpanels\expanded_settings.py


import customtkinter as ctk
from utils.widget import build_numeric_input, create_channel_widget
from logic.tais_acquisition.grid_calculation import update_scan_info


def add_separator(parent, row, col, colspan=1, pady=8):
    sep = ctk.CTkFrame(
        parent,
        height=1,
        fg_color="#444444"   # subtle gray line
    )
    sep.grid(row=row, column=col, columnspan=colspan, sticky="ew", padx=5, pady=pady)
    
def expanded_settings(app, frame):
    ''' 
    Create the expanded settings, but doesnt show them
    '''
    # Build dynamicly the columns
    for col in range(3):
        frame.grid_columnconfigure(col, weight=1, uniform="col")
        
    # Side functions to build the theme-related columns
    build_trigger_column(app, frame, col=0)
    build_signal_column(app, frame, col=1)
    build_other_column(app, frame, col=2)

def build_trigger_column(app, parent, col):
    """
    Build the entire TRIGGER column inside the shared 3‑column grid.
    parent = the 'inputs' frame
    col    = which column index to write into (0)
    """

    row = 0  # shared row counter for this column
    
    # Trigger Channel & Toggle
    create_channel_widget(app, parent, row, col, trigger=True)

    row += 2

    # Trigger Vertical Scale (mV/div)
   
    ctk.CTkLabel(parent, text="TGR Vertical Scale (mV/div)").grid(
       row=row, column=col, sticky="w", padx=7, pady=4   )
   
    millivolt_div_options = ["0.5","1", "2", "5", "10", "20", "50", "100", "200", "500"]
    
    ctk.CTkOptionMenu(
        parent,
        values=millivolt_div_options,
        variable=app.scope_vars['tgr_vertical_scale_mv']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    row += 2
    
    # Trigger Level
    tl_frame = ctk.CTkFrame(parent, fg_color="transparent")
    tl_frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)


    ctk.CTkLabel(
        parent,
        text="Trigger Level (mV)",
        anchor="w",
        justify="left"
    ).grid(row=row, column=col, sticky="w", padx=7, pady=4    )
    

    widget, _ = build_numeric_input(parent=tl_frame,
                                    var=app.scope_vars['trigger_level_mv'],
                                    step=0.1,
                                    width=80
                                )
    widget.grid(sticky="n")
       

    row += 2
    

    # Trigger Manual Offset
    tgr_off_frame = ctk.CTkFrame(parent, fg_color="transparent")
    tgr_off_frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    
    ctk.CTkLabel(
        parent,
        text="TGR Manual Offset (mV)",
        anchor="w",
        justify="left"
    ).grid(row=row, column=col, sticky="w", padx=7, pady=4    )
    

    tgr_offset_widget, offset_inputs = build_numeric_input(parent=tgr_off_frame,
                                                        var=app.scope_vars['tgr_offset_mv'],
                                                        step=1,
                                                        width=80
                                                    )
    tgr_offset_widget.grid(sticky="n")
    
    
    row += 2
    
    #Trigger vertical position
    ctk.CTkLabel(parent, text="TGR Vertical Position (div)").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    pos_widget, _ = build_numeric_input(
        parent=parent,
        var=app.scope_vars["tgr_vertical_position_div"],
        step=1e-2,  
        width=80
    )
    pos_widget.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    row += 2
    
    add_separator(parent, row=row, col=col, colspan=1)
    row += 1
    
    
    # Bandwidth
    ctk.CTkLabel(parent, text="TGR Bandwidth (MHz)").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )

    ctk.CTkOptionMenu(
        parent,
        values=["20", "50", "100", "200", "350", "FUll"],
        variable=app.scope_vars['tgr_bandwidth_mhz']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2
    


    # Coupling
    ctk.CTkLabel(parent, text="TGR Coupling").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    ctk.CTkOptionMenu(
        parent,
        values=["DC 1MΩ", "DC 50Ω", "AC"],
        variable=app.scope_vars["tgr_coupling"]
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2
    
    add_separator(parent, row=row, col=col, colspan=1)
    row += 1
    
    # Trigger  Mode
    ctk.CTkLabel(parent, text="Trigger Mode").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    ctk.CTkOptionMenu(
        parent,
        values=["Normal"],# "Auto", "Freerun],
        # Only single is enabled, considering the type of experiment
        variable=app.scope_vars['trigger_mode']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2
    
    # Trigger Event Mode
    ctk.CTkLabel(parent, text="Trigger Event Mode").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    ctk.CTkOptionMenu(
        parent,
        values=["Single"],# "Sequence"],
        # Only single is enabled, considering the type of experiment
        variable=app.scope_vars['trigger_event_mode']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2
    

    # Trigger Type
    ctk.CTkLabel(parent, text="Trigger Type").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    ctk.CTkOptionMenu(
        parent,
        values=["EDGE"],# ,"GLITCH", "INTERVAL"]
        # Only EDGE is enabled, considering the type of esperiment
        variable=app.scope_vars["trigger_type"]
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2

    # Trigger Edge
    ctk.CTkLabel(parent, text="Trigger Edge").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )

    ctk.CTkOptionMenu(
        parent,
        values=["Positive", "Negative", "Either"],
        variable=app.scope_vars['trigger_edge']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=(4,7)) #note: higher pad, being the last one

    row += 2

    # Return the last used row index (optional, if you want to chain builders)
    return row



def build_signal_column(app, parent, col):
    """
    Build the SIGNAL column inside the shared 3‑column grid.
    parent = the 'inputs' frame
    col    = which column index to write into (1)
    """

    row = 0

    # Signal Channel & Toggle
    create_channel_widget(app, parent, row, col)

    row += 2
    
    # Vertical Scale (mV/div) 
    ctk.CTkLabel(parent, text="Vertical Scale (mV/div)").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    millivolt_div_options = ["0.5","1", "2", "5", "10", "20", "50", "100", "200", "500"]
    
    ctk.CTkOptionMenu(
        parent,
        values=millivolt_div_options,
        variable=app.scope_vars['vertical_scale_mv']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    row += 2
    
    # Auto Offset 
    ctk.CTkLabel(parent, text="Auto Offset").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    

    auto_offset_switch = ctk.CTkSwitch(
        parent,
        text="Enable Auto Offset",
        variable=app.scope_vars['auto_offset']
    )
    auto_offset_switch.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    # row += 2
    row += 1

    auto_offset_pump_switch = ctk.CTkSwitch(
        parent,
        text="with Pump ON",
        variable=app.scope_vars['auto_offset_pump']
    )
    auto_offset_pump_switch.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2
    

    # ---- Manual Offset ----
    off_frame = ctk.CTkFrame(parent, fg_color="transparent")
    off_frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    
    ctk.CTkLabel(
        parent,
        text="Manual Offset (mV)",
        anchor="w",
        justify="left"
    ).grid(row=row, column=col, sticky="w", padx=7, pady=4    )
    

    offset_widget, offset_inputs = build_numeric_input(parent=off_frame,
                                                        var=app.scope_vars['offset_mv'],
                                                        step=1,
                                                        width=80
                                                    )
    offset_widget.grid(sticky="n")
    
    
    # Disable/enable based on Auto Offset
    def update_offset_state(*args):
        if app.scope_vars['auto_offset'].get():
            auto_offset_pump_switch.configure(state="normal")
            # manual_offset_label.configure(text_color=DISABLED_TEXT_COLOR)
            for off_input in offset_inputs:
                off_input.configure(state="disabled")
        else:
            auto_offset_pump_switch.configure(state="disabled")
            # manual_offset_label.configure(text_color=NORMAL_TEXT_COLOR)
            for off_input in offset_inputs:
                off_input.configure(state="normal")
    
    app.scope_vars['auto_offset'].trace("w", update_offset_state)
    update_offset_state()
    
    row += 2
    
    
    # Vertical position
    ctk.CTkLabel(parent, text="Vertical Position (div)").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    pos_widget, _ = build_numeric_input(
        parent=parent,
        var=app.scope_vars["vertical_position_div"],
        step=1e-2,  
        width=80
    )
    pos_widget.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    row += 2
    
    add_separator(parent, row=row, col=col, colspan=1)
    row += 1

    # Bandwidth
    ctk.CTkLabel(parent, text="Bandwidth (MHz)").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )


    ctk.CTkOptionMenu(
        parent,
        values=["20", "50", "100", "200", "350", "FULL"],
        variable=app.scope_vars['bandwidth_mhz']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2
    
    #  High Definition mode

    ctk.CTkSwitch(
        parent,
        text="HD Resol. (10MHz)",
        variable=app.scope_vars['hd_resolution']
    ).grid(row=row, column=col, sticky="w", padx=7, pady=4)

    
    row += 1

    # Coupling
    ctk.CTkLabel(parent, text="Coupling").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    ctk.CTkOptionMenu(
        parent,
        values=["DC 1MΩ", "DC 50Ω", "AC"],
        variable=app.scope_vars["coupling"]
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2


    
    # Acquisition mode | Valid options: SAMPle | PDETect | ENVelope | AVERage, thogh sample doesnt work
    ### hardcoded to AVERage
    ctk.CTkLabel(parent, text="Acq. Mode").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )


    ctk.CTkOptionMenu(
        parent,
        values=["Average"],#["SAMPle" , "PDETect","ENVelope" ,"AVERage"], #FIXME: working on the sample option
        variable=app.scope_vars['acq_mode']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    row += 2


    add_separator(parent, row=row, col=col, colspan=1)
    row += 1
    

    row += 2


    return row



def build_other_column(app, parent, col):
    """
    Build the OTHER SETTINGS column inside the shared 3‑column grid.
    parent = the 'inputs' frame
    col    = which column index to write into (2)
    """

    row = 0
    

    # Time Scale
    ctk.CTkLabel(parent, text="Time Scale").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )

    time_numbers = ["1", "2", "3","4", "5","6","8", "10", "20","40", "50","60","80", "100", "250", "500"]
    time_units = ["ns", "µs", "ms"]


    t_frame = ctk.CTkFrame(parent, fg_color="transparent")
    t_frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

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
    
    
    # Laser Repetition Rate
    ctk.CTkLabel(parent, text="Laser Repetition Rate").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )

    rep_frame = ctk.CTkFrame(parent, fg_color="transparent")
    rep_frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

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

    #Update the scan_info_box in the Tais panel
    app.scope_vars['repetition_unit'].trace_add("write",
                lambda *args,  app=app, box = app.scan_info_box:
                update_scan_info(app, box))

    app.scope_vars['repetition_value'].trace_add("write",
                lambda *args,  app=app, box = app.scan_info_box:
                update_scan_info(app, box))

    row += 2

    # Number of Averages
    ctk.CTkLabel(parent, text="Number of Averages").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )

    averages_options = ["1","10", "100","500", "1'000", "5'000", "10'000", "50'000",
                        "100'000", "500'000", "1'000'000", "10'000'000", "15'000'000"]


    ctk.CTkOptionMenu(
        parent,
        values=averages_options,
        variable=app.scope_vars['number_of_averages']
    ).grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)

    #Update the scan_info_box in the Tais panel
    app.scope_vars['number_of_averages'].trace_add("write",
                lambda *args,  app=app, box = app.scan_info_box:
                update_scan_info(app, box))

    row += 2
    
    # Fast Segmentation

    fast_seg_switch= ctk.CTkSwitch(
                            parent,
                            text="Fast Segmentation",
                            variable=app.scope_vars['fast_segmentation']
                        )
    fast_seg_switch.grid(row=row, column=col, sticky="w", padx=7, pady=4)

    row += 1
    
        
    # Display

    display_switch = ctk.CTkSwitch(
        parent,
        text="Remote Display",
        variable=app.scope_vars["display"],
        onvalue="ON",
        offvalue="OFF"
    )
    display_switch.grid(row=row, column=col, sticky="w", padx=7, pady=4)
    
    row += 1
        
    add_separator(parent, row=row, col=col, colspan=1)
    row += 1
    

    # --- Record Length ---
    # Toggle
    rl_switch = ctk.CTkSwitch(
        parent,
        text="Auto Record Length",
        variable=app.scope_vars["RLmode"],
        onvalue="AUTO",
        offvalue="MAN"

    )
    rl_switch.grid(row=row, column=col, sticky="w", padx=7, pady=4)
    
    row += 1
    
    # Frame
    rl_frame = ctk.CTkFrame(parent, fg_color="transparent")
    rl_frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    # Label
    rl_label = ctk.CTkLabel(
        parent,
        text="Maximum Record Length (pts)",
        anchor="w",
        justify="left"
    )
    rl_label.grid(row=row, column=col, sticky="w", padx=7, pady=4)
    
    # Two separate entries
    rl_auto_widget, _ = build_numeric_input(
        parent=rl_frame,
        var=app.scope_vars["record_length_max"],
        step=100,
        width=80
    )
    rl_manual_widget, _ = build_numeric_input(
        parent=rl_frame,
        var=app.scope_vars["record_length_manual"],
        step=100,
        width=80
    )
    
    # Place both, but hide manual initially
    rl_auto_widget.grid(row=0, column=0)
    rl_manual_widget.grid(row=0, column=0)
    rl_manual_widget.grid_remove()
    
    def update_rl_mode(*args):
        auto = (app.scope_vars["RLmode"].get() == "AUTO")
    
        if auto:
            rl_label.configure(text="Maximum Record Length (pts)")
            rl_manual_widget.grid_remove()
            rl_auto_widget.grid()
        else:
            rl_label.configure(text="Samples per Waveform (pts)")
            rl_auto_widget.grid_remove()
            rl_manual_widget.grid()
    
    app.scope_vars["RLmode"].trace("w", update_rl_mode)
    update_rl_mode()
    
    row += 2
    
    add_separator(parent, row=row, col=col, colspan=1)
    row += 1
    
    # --- Sample Rate ---
    sr_switch = ctk.CTkSwitch(
        parent,
        text="Auto Sample Rate",
        variable=app.scope_vars["SRmode"],
        onvalue="AUTO",
        offvalue="MAN"
    )
    sr_switch.grid(row=row, column=col, sticky="w", padx=7, pady=4)
    
    row += 1
    
    sr_frame = ctk.CTkFrame(parent, fg_color="transparent")
    sr_frame.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    sr_label = ctk.CTkLabel(
        parent,
        text="Minimum Sample Rate (Hz)",
        anchor="w",
        justify="left"
    )
    sr_label.grid(row=row, column=col, sticky="w", padx=7, pady=4)
    
    # Two entries
    sr_auto_widget, _ = build_numeric_input(
        parent=sr_frame,
        var=app.scope_vars["sample_rate_min"],
        step=1e6,
        width=80
    )
    sr_manual_widget, _ = build_numeric_input(
        parent=sr_frame,
        var=app.scope_vars["sample_rate_manual"],
        step=1e6,
        width=80
    )
    
    sr_auto_widget.grid(row=0, column=0)
    sr_manual_widget.grid(row=0, column=0)
    sr_manual_widget.grid_remove()
    
    def update_sr_mode(*args):
        auto = (app.scope_vars["SRmode"].get() == "AUTO")
    
        if auto:
            sr_label.configure(text="Minimum Sample Rate (Hz)")
            sr_manual_widget.grid_remove()
            sr_auto_widget.grid()
        else:
            sr_label.configure(text="Exact Sample Rate (Hz)")
            sr_auto_widget.grid_remove()
            sr_manual_widget.grid()
    
    app.scope_vars["SRmode"].trace("w", update_sr_mode)
    update_sr_mode()
    
    row += 2
    

    add_separator(parent, row=row, col=col, colspan=1)
    row += 1
    
    # --- Horizontal Position ---
    ctk.CTkLabel(parent, text="Horizontal Position (s)").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    pos_widget, _ = build_numeric_input(
        parent=parent,
        var=app.scope_vars["horizontal_position_s"],
        step=1e-9,   # 1 ns step, adjust if needed
        width=80
    )
    pos_widget.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    row += 2
    
    # --- Reference Point ---
    ctk.CTkLabel(parent, text="Reference Point (%)").grid(
        row=row, column=col, sticky="w", padx=7, pady=4
    )
    
    ref_widget, _ = build_numeric_input(
        parent=parent,
        var=app.scope_vars["reference_point_pct"],
        step=1,      # 1% step
        width=80
    )
    ref_widget.grid(row=row + 1, column=col, sticky="w", padx=7, pady=4)
    
    row += 2


    return row