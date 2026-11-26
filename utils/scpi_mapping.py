# -*- coding: utf-8 -*-
"""
Created on Sun Jan 11 19:25:49 2026

@author: dario
"""
# utils\scpi_mapping.py


def convert_input_to_SCPI(GUI_inputs):
    """
    Converts GUI input values into SCPI‑compatible scope settings.
    Returns a new dictionary called scope_settings with all the settings in SCPI format.
    """
    # --- Normalize Tkinter variables (StringVar, IntVar, etc.) ---
    scope_settings = {}
    for key, value in GUI_inputs.items():
        try:
            # Tkinter variables have .get()
            scope_settings[key] = value.get()
        except AttributeError:
            # Normal Python values
            scope_settings[key] = value


    # --- pump autooffset toggle ---
    toggle_map = {True: "ON", False: "OFF"}
    
    if "auto_offset_pump" in scope_settings:
        val = scope_settings["auto_offset_pump"]
        scope_settings["auto_offset_pump"] = toggle_map.get(val, val)



    # --- Chennel toggle rules ---
    channel_toggle_keys = {"signal_enabled", "trigger_enabled"}
    channel_toggle_map = {
        True: "ON",
        False: "OFF",
        }
    
    for key in channel_toggle_keys:
        if key in scope_settings:
            old = scope_settings[key]
            scope_settings[key] = channel_toggle_map.get(old, old)
    

    # --- Bandwidth rules ---
    bandwidth_keys = {"bandwidth_mhz", "tgr_bandwidth_mhz"}
    bandwidth_map = {
        "20": "B20",
        "50": "B50",
        "100": "B100",
        "200": "B200",
        "350": "B350",
        "FULL": "FULL",
    }

    for key in bandwidth_keys:
        if key in scope_settings:
            old = scope_settings[key]
            scope_settings[key] = bandwidth_map.get(old, old)

    # --- Coupling rules ---
    coupling_keys = {"coupling", "tgr_coupling"}
    coupling_map = {
        "DC 1MΩ": "DCLimit",
        "DC 50Ω": "DC",
        "AC": "AC",
    }

    for key in coupling_keys:
        if key in scope_settings:
            old = scope_settings[key]
            scope_settings[key] = coupling_map.get(old, old)

    # --- Acquisition mode ---
    acq_map = {"Average": "AVER"}
    if "acq_mode" in scope_settings:
        old = scope_settings["acq_mode"]
        scope_settings["acq_mode"] = acq_map.get(old, old)


    # --- Trigger mode ---
    trigger_mode_map = {
        "Normal":  "NORM",
        "Auto":    "AUTO",
        "Freerun": "FRE",
    }
    
    if "trigger_mode" in scope_settings:
        old = scope_settings["trigger_mode"]
        scope_settings["trigger_mode"] = trigger_mode_map.get(old, old)

    # --- Trigger event mode ---
    trigger_map = {"Single": "SING"}
    if "trigger_event_mode" in scope_settings:
        old = scope_settings["trigger_event_mode"]
        scope_settings["trigger_event_mode"] = trigger_map.get(old, old)

    # --- Edge polarity ---
    edge_map = {
        "Negative": "NEG",
        "Positive": "POS",
        "Either": "EITH",
    }
    if "edge" in scope_settings:
        old = scope_settings["edge"]
        scope_settings["edge"] = edge_map.get(old, old)

    # --- Number of averages ---
    if "number_of_averages" in scope_settings:
        raw = scope_settings["number_of_averages"]
        if isinstance(raw, str):
            cleaned = raw.replace("'", "")
            if cleaned.isdigit():
                scope_settings["number_of_averages"] = int(cleaned)
                
    # --- Fast segmentation rule (has to be after the Number of averages rule)---
    if "number_of_averages" in scope_settings and "fast_segmentation" in scope_settings:
        try:
            segments = int(scope_settings["number_of_averages"])
            status = "ON" if scope_settings["fast_segmentation"] else "OFF"            
            if segments >=10000:
                segments = 'MAX'
            scope_settings["fast_segmentation"] = (segments, status)
        except Exception:
            pass
    
    # ---HD Resolution MODE rule ---
    if "hd_resolution" in scope_settings:
        # Translating from bool to string 
        status = "ON" if scope_settings["hd_resolution"] else "OFF"            
        scope_settings["hd_resolution"] = status


    # --- Time scale conversion ---
    if "time_value" in scope_settings and "time_unit" in scope_settings:
        value = scope_settings["time_value"]
        unit = scope_settings["time_unit"]

        # Normalize microseconds: µs or us
        if unit in ("µs", "us", "\u00b5s"):
            multiplier = 1e-6
        elif unit == "ns":
            multiplier = 1e-9
        elif unit == "ms":
            multiplier = 1e-3
        else:
            multiplier = 1  # fallback: seconds as defalut

        scope_settings["time_scale_s"] = float(value) * multiplier



    # --- Record length ---
    if "RLmode" in scope_settings:
        mode = scope_settings.get("RLmode")
        if mode == "AUTO":
            value = scope_settings.get("record_length_max")
        else:
            value = scope_settings.get("record_length_manual")

        scope_settings["record_length"] = (mode, value)

    # --- Sample rate ---
    if "SRmode" in scope_settings:
        mode = scope_settings.get("SRmode")
        if mode == "AUTO":
            value = scope_settings.get("sample_rate_min")
        else:
            value = scope_settings.get("sample_rate_manual")

        scope_settings["sample_rate"] = (mode, value)



    # --- Laser repetition rate conversion (to Hz) ---
    if "repetition_value" in scope_settings and "repetition_unit" in scope_settings:
        value = float(scope_settings["repetition_value"])
        unit = scope_settings["repetition_unit"]
    
        if unit == "Hz":
            multiplier = 1
        elif unit == "kHz":
            multiplier = 1e3
        elif unit == "MHz":
            multiplier = 1e6
        else:
            multiplier = 1  # fallback
    
        scope_settings["laser_repetition_rate_hz"] = value * multiplier
        
        

    return scope_settings