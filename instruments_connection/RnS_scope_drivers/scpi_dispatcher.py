# -*- coding: utf-8 -*-
"""
Created on Sat Jan 17 12:06:22 2026

@author: dario
"""

# instruments_connection\RnS_scope_drivers\RnS_oscilloscope_pkg\scpi_dispatcher.py

from utils.scpi_mapping import convert_input_to_SCPI

#  SCPI DEPENDENCY MAP / Helps to manage double variable inputs
SCPI_DEPENDENCIES = {
    "time_scale_s": ["time_value", "time_unit"],
    "laser_repetition_rate_hz": ["repetition_value", "repetition_unit"],
    "fast_segmentation": ["number_of_averages","fast_segmentation"], 
    "record_length": ["RLmode", "record_length_max", "record_length_manual"], #RL max for AUTO, value for MAN
    "sample_rate":  ["SRmode", "sample_rate_min", "sample_rate_manual"],      #SR min for AUTO, value for MAN
}


#  APPLY SCPI SETTING / calls the drivers and prints for developer
def apply_scope_setting(app, scpi_key, scpi_value):
    """Instead of sending to oscilloscope, print + show in GUI."""
    msg = f"{scpi_key} → {scpi_value}"
    print("[APPLY]", msg)
    # update_status(app, 'oscilloscope', msg, delay_ms=5) #for debugging
       
    # Send to oscilloscope driver
    dispatch_scpi_to_driver(app, scpi_key, scpi_value)


#  BINDING LOGIC
def bind_var(app, var_name):
    tk_var = app.scope_vars[var_name]

    def callback(*_):
        # Update the GUI settings dictionary
        gui_value = tk_var.get()
        app.scope_settings[var_name] = gui_value
        
        # Apply only SCPI keys that actually map to a driver
        scpi_single = convert_input_to_SCPI({var_name: gui_value})
        # Apply the single-input raw GUI change and print the change
        #    This prints things like:  [APPLY] time_value → 4.0        
        for scpi_key, scpi_value in scpi_single.items():
            if scpi_key in SCPI_DRIVER_MAP:
                apply_scope_setting(app, scpi_key, scpi_value)


        # Apply multi-input via the  SCPI mappings
        #    Example: time_value + time_unit → time_scale_s
        for scpi_key, gui_keys in SCPI_DEPENDENCIES.items(): 
            # Only recompute if this variable is part of the dependency
            if var_name in gui_keys:

                # Skip until all required GUI keys exist
                if any(k not in app.scope_settings for k in gui_keys):
                    continue

                # Build a subset of the needed GUI keys
                subset = {k: app.scope_settings[k] for k in gui_keys}

                # Convert this subset to SCPI
                scpi_subset = convert_input_to_SCPI(subset)

                # Apply the SCPI value (e.g., time_scale_s → 4e-06)
                apply_scope_setting(app, scpi_key, scpi_subset[scpi_key])

    # Bind callback to Tk variable changes
    tk_var.trace_add("write", callback)
    

#%%  SCPI → DRIVER FUNCTION MAP and Dispacher

SCPI_DRIVER_MAP = {
    # Horizontal
    "time_scale_s": lambda scope, v: scope.set_timescale(time_per_div=v),   

    # Record length
    "record_length": lambda scope, mode, value: scope.driver_record_length(mode, value),

    # Sample rate
    "sample_rate": lambda scope, mode, value: scope.driver_sample_rate(mode, value),

    # Horizontal position 
    "horizontal_position_s": lambda scope, v, ch: scope.set_horizontal_position(
        channel=ch, position_seconds=v),
    
    # Reference point in percentage of poits
    "reference_point_pct": lambda scope, v, ch: scope.set_reference_point(
        channel=ch, percentage=v),

    # Vertical (signal channel)
    "signal_channel": lambda scope, ch: scope.show_channel(channel=ch),
    
    "vertical_scale_mv": lambda scope, v, ch: scope.set_vertical_scale(
        channel=ch, volts_per_div=v/1000),
    
    "offset_mv": lambda scope, v, ch: scope.set_vertical_offset(
        channel=ch, offset_volts=v/1000),
    
    # Vertical position
    "vertical_position_div": lambda scope, div, ch:
    scope.set_vertical_position(channel=ch, position_divs=div),

    "bandwidth_mhz": lambda scope, v, ch: scope.set_bandwidth(
        channel=ch, bandwidth=v),
    
    "coupling": lambda scope, v, ch: scope.set_coupling(
        channel=ch, coupling=v),
    
    "signal_enabled": lambda scope, v, ch: scope.show_channel(
        channel=ch, state=v, verbose=True),

    # --- Trigger controls using split functions ---
    "trigger_channel": lambda scope, ch: scope.set_trigger_source(source=ch),
    
    "trigger_level_mv": lambda scope, v, ch: scope.set_trigger_level(level=v / 1000),

    "tgr_vertical_position_div": lambda scope, div, ch:
        scope.set_vertical_position(channel=ch, position_divs=div),

    "trigger_mode": lambda scope, v: scope.set_trigger_mode(mode=v),
    
    "trigger_event_mode": lambda scope, v, ch: scope.set_trigger_event_mode(mode=v),
    
    "trigger_type": lambda scope, v, ch: scope.set_trigger_type(trg_type=v),
    
    "trigger_edge": lambda scope, v, ch: scope.set_trigger_edge(edge=v),
    
    "trigger_enabled": lambda scope, v, ch: scope.show_channel(
        channel=ch, state=v, verbose=True),
    
    "tgr_vertical_scale_mv": lambda scope, v, ch: scope.set_vertical_scale(
        channel=ch, volts_per_div=v/1000),
    
    "tgr_offset_mv": lambda scope, v, ch: scope.set_vertical_offset(
        channel=ch, offset_volts=v/1000),
    
    "tgr_bandwidth_mhz": lambda scope, v, ch: scope.set_bandwidth(
        channel=ch, bandwidth=v),

    # Acquisition
    "acq_mode": lambda scope, v: scope.set_acquisition_mode(v),
    "number_of_averages": lambda scope, v: scope.set_averaging_count(count=v), 
    
    # Other Settings
    "display": lambda scope, v: scope.set_remote_display(status=v),
    
    "hd_resolution": lambda scope, v: scope.set_HD_acquisition(bandwidth_Hz=10, status=v),
    
    "fast_segmentation": lambda scope, segments, v: scope.enable_segmented_memory(segments, status=v), 
    
    # Laser repetition rate (if needed)
    "laser_repetition_rate_hz": lambda scope, v: None,
    }

#  DISPATCHER
def dispatch_scpi_to_driver(app, scpi_key, scpi_value):
    """
    Calls the correct oscilloscope driver function based on the SCPI key.
    """
    # Early exit if scope not ready
    try:
        scope = app.RSscope
    except AttributeError:
        print("[DISPATCH] App has no RSscope yet → skipping")
        return

    # If the SCPI key is not mapped, ignore it
    if scpi_key not in SCPI_DRIVER_MAP:
        print(f"[DISPATCH] No driver mapping for {scpi_key}")
        return

    # Some functions need the signal or trigger channel
    signal_ch = app.scope_settings.get("signal_channel", "CHAN1")
    trigger_ch = app.scope_settings.get("trigger_channel", "CHAN3")

    # Select channel depending on key
    if scpi_key.startswith("tgr_") or scpi_key.startswith("trigger_"):
        channel = trigger_ch
    else:
        channel = signal_ch

    # Call the mapped function
    func = SCPI_DRIVER_MAP[scpi_key]

    try:
        # Try calling with (scope, value, channel)
        # func(scope, scpi_value, channel)
        if isinstance(scpi_value, tuple): #☺New version to upack tuple
            func(scope, *scpi_value)
        else:
            func(scope, scpi_value, channel)
                
    except TypeError:
        # Fallback: function only needs (scope, value)
        func(scope, scpi_value)

    print(f"[DISPATCH] {scpi_key} → driver OK")