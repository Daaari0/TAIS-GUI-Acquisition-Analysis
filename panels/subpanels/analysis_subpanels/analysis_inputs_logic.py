# -*- coding: utf-8 -*-
"""
Created on Sat Jan  3 12:37:49 2026

@author: dario
"""
# panels\subpanels\analysis_subpanels\analysis_input_logic.py


def toggle_baseline_button(app):
    # Toggle availability of baseline sub-options based on the master checkbox state
    if app.analysis_vars['subtract_baseline'].get():
        app.baseline_button.configure(state="normal")
    else:
        app.baseline_button.configure(state="disabled")
        # Clear out any stale file selection paths when disabling the feature
        app.baseline_label.configure(text="")


def toggle_subsample_entry(app):
    # Enable or disable the data smoothing input field based on checkbox state
    if app.analysis_vars['smoothing'].get():
        app.subsample_entry.configure(state="normal")
    else:
        app.subsample_entry.configure(state="disabled")