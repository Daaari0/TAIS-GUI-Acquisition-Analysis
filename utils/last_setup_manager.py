# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 17:42:19 2025

@author: dario
"""

# utils\last_setup_manager.py


import json
import os

LAST_SETUP_FILE = "last_setup.json"


def save_last_setup(app):
    """Gathers the current state of GUI variables across multiple panels
    and save them into a JSON configuration file for session persistence.
    """

    data = {
        # SAFEGUARD: Some keys in scope_vars might be raw data types rather than UI variables.
        # Check for the '.get()' method dynamically to prevent AttributeError crashes.
        "scope_vars": {
            key: (var.get() if hasattr(var, "get") else None)
            for key, var in app.scope_vars.items()
        },
        # EXCLUSION: skip 'save_data' and 'save_folder'
        #because the user must decide everytime in the popup panel
        "tais_vars": {
            key: var.get()
            for key, var in app.tais_vars.items()
            if key not in ["save_data", "save_folder"]
        },
        # Standard extraction for other configurations
        "stage_vars": {
            key: var.get() for key, var in getattr(app, "stage_vars", {}).items()
        },
        "metadata_vars": {
            key: var.get() for key, var in app.metadata_vars.items()
        },
        "analysis_vars": {
            key: var.get() for key, var in app.analysis_vars.items()
        },
    }

    # Dump the gathered state to the global file path.
    # 'indent=4' keeps the file human-readable for debugging setup files.
    with open(LAST_SETUP_FILE, "w") as f:
        json.dump(data, f, indent=4)

    print("\nSaved last setup.")
    

def load_last_setup(app):
    """Load last setup for scope and TAIS."""

    # --- FILE PATH RESOLUTION ---
    # ROOT_DIR points to the directory containing this specific script.
    ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
    # MAIN_DIR steps up one level to the project's root folder.
    MAIN_DIR = os.path.dirname(ROOT_DIR)
    # Target the 'last_setup.json' configuration file located in the root folder.
    LAST_SETUP_FILE = os.path.join(MAIN_DIR, "last_setup.json")

    # --- FALLBACK MECHANISM ---
    # If the application is being run for the first time (or the file was deleted),
    # generate a fresh JSON file using the current UI defaults so the app doesn't crash.
    if not os.path.exists(LAST_SETUP_FILE):
        print("No last_setup.json found. Creating one with defaults.")
        save_last_setup(app)
        return

    # --- DE-SERIALIZATION & ERROR HANDLING ---
    try:
        with open(LAST_SETUP_FILE, "r") as f:
            data = json.load(f)
    except Exception as e:
        # Catch JSON corruption or OS read permission issues
        # Aborts loading to prevent injecting partial or broken configurations.
        print("Error reading last_setup.json:", e)
        return

    # --- DATA APPLICATION ---
    # Map the JSON root keys ('group_name') directly to their matching
    # live dictionary objects on the application instance ('group_ref').
    attribute_list = {
        "scope_vars": app.scope_vars,
        "tais_vars": app.tais_vars,
        "stage_vars": app.stage_vars,
        "metadata_vars": app.metadata_vars,
        "analysis_vars": app.analysis_vars,
    }

    # Dynamically loop through each configuration group.
    for group_name, group_ref in attribute_list.items():
        # Safeguard: Verify the key exists in the JSON file before attempting to load it.
        # This keeps the app stable even if an older setup file is missing a newer panel's keys.
        if group_name in data:
            # Inject the saved values directly into the corresponding UI tracking variables.
            apply_settings_to_group(group_ref, data[group_name])

    print("\nLoaded last setup.")



def apply_settings_to_group(var_group, settings):
    """Apply settings to a dict of Tk variables."""
    for key, value in settings.items():
        # HARD EXCLUSION: Never restore 'save_data' nor 'save_folder'.
        if key in ["save_data", "save_folder"]:
            continue

        # SAFEGUARD: Only update if the key actually exists in the active UI panel.
        # This prevents crashes if an old 'last_setup.json' contains deprecated keys,
        # or if the UI structure has changed since the last save.
        if key in var_group:
            try:
                # Update the live Tkinter variable (e.g., StringVar, IntVar) with the saved value.
                var_group[key].set(value)
            except Exception as e:
                print(f"Could not apply setting {key}: {e}")