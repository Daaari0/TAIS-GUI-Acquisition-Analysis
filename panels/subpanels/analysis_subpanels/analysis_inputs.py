# -*- coding: utf-8 -*-
"""
Created on Sat Jan  3 12:32:19 2026

@author: dario
"""
# panels\subpanels\analysis_subpanels\analysis_inputs.py

import customtkinter as ctk
from .analysis_inputs_logic import toggle_baseline_button, toggle_subsample_entry
from utils.file_manager import select_baseline_file, select_data_folder


def build_analysis_left_inputs(app, input_panel):
    """
    Build the entire LEFT INPUT PANEL for the Analysis panel.
    This function is a direct modular extraction of the original code.
    Comments and structure preserved exactly as requested.
    """

    # %% LEFT INPUT PANEL

    inner = ctk.CTkFrame(input_panel)
    inner.pack(anchor="center", pady=0)   
    
    
    # --- File Manager ---
    ctk.CTkLabel(
        inner, text="File Manager",
        font=ctk.CTkFont(size=14, weight="bold")
    ).pack(anchor="w", padx=10, pady=(10, 0))

    app.analysis_vars["data_folder"] = ctk.StringVar()  #should be empty at start
    folder_frame = ctk.CTkFrame(inner)
    folder_frame.pack(anchor="w", pady=5, padx=15)

    # ctk.CTkLabel(folder_frame, text="Data folder").pack(side="left", padx=5)
    ctk.CTkButton(
        folder_frame, text="Select Data Folder",
        command=lambda: _select_folder(app)
    ).pack(side="left", padx=0)

    app.folder_label = ctk.CTkLabel(
        folder_frame, text="", font=ctk.CTkFont(size=12, weight="bold")
    )

    def _select_folder(app):
        select_data_folder(app)
        # pack the label once the folder is selected to hide the colored-frame
        app.folder_label.pack(side="left", padx=15)

    # --- Baseline subtraction ---
    baseline_frame = ctk.CTkFrame(inner, fg_color="transparent")
    baseline_frame.pack(anchor="w", pady=5, padx=10)

    baseline_cb = ctk.CTkCheckBox(
        baseline_frame,
        text="Subtract baseline/reference",
        variable=app.analysis_vars["subtract_baseline"],
        command=lambda: toggle_baseline_button(app)
    )
    baseline_cb.pack(side="left", padx=5)

    app.baseline_button = ctk.CTkButton(
        baseline_frame,
        text="Select Baseline File",
        command=lambda: select_baseline_file(app),
        state="disabled"
    )
    app.baseline_button.pack(side="left", padx=5)

    app.baseline_label = ctk.CTkLabel(
        baseline_frame, text="", font=ctk.CTkFont(size=12, weight="bold")
    )
    app.baseline_label.pack(side="left", padx=5)

    # --- Smoothing + Subsample ---
    smooth_frame = ctk.CTkFrame(inner, fg_color="transparent")
    smooth_frame.pack(anchor="w", pady=5, padx=10)

    smooth_cb = ctk.CTkCheckBox(
        smooth_frame,
        text="Smoothing + Subsample",
        variable=app.analysis_vars['smoothing'],
        command=lambda: toggle_subsample_entry(app)
    )
    smooth_cb.pack(side="left", padx=5)

    app.subsample_entry = ctk.CTkEntry(
        smooth_frame,
        textvariable=app.analysis_vars['subsample_factor'],
        width=60,
        state="normal" if app.analysis_vars['smoothing'].get() else "disabled"
    )
    app.subsample_entry.pack(side="left", padx=5)

    # separator
    ctk.CTkFrame(inner, height=2, fg_color="#444444").pack(
        fill="x", padx=10, pady=10
    )

    #%% FIT MANAGER
    
    ctk.CTkLabel(
        inner, text="FIT Manager",
        font=ctk.CTkFont(size=14, weight="bold")
    ).pack(anchor="w", padx=10, pady=(10, 0))

    # Fit start x0
    # app.analysis_vars["x0"] = ctk.StringVar(value="0.8")
    fit_frame = ctk.CTkFrame(inner, fg_color="transparent")
    fit_frame.pack(anchor="w", pady=5, padx=10)
    # FIXME: change x0 from string into number: make sure analysis still works

    ctk.CTkLabel(fit_frame, text="Fit start (µs) t = ").pack(side="left", padx=5)
    ctk.CTkEntry(
        fit_frame, textvariable=app.analysis_vars["x0"], width=80
    ).pack(side="left", padx=5)

    # --- Initial guesses ---
    ctk.CTkLabel(
        inner, text="Initial Guesses",
        font=ctk.CTkFont(size=11, weight="bold")
    ).pack(anchor="w", padx=10, pady=(10, 0))

    # Row 1: A and τ
    guess_row1 = ctk.CTkFrame(inner, fg_color="transparent")
    guess_row1.pack(anchor="w", pady=5, padx=10)

    ctk.CTkLabel(guess_row1, text="A").pack(side="left", padx=5)
    ctk.CTkEntry(
        guess_row1, textvariable=app.analysis_vars['guess_ampl'], width=80
    ).pack(side="left", padx=5)

    ctk.CTkLabel(guess_row1, text="τ (µs)").pack(side="left", padx=5)
    ctk.CTkEntry(
        guess_row1, textvariable=app.analysis_vars['guess_tau'], width=80
    ).pack(side="left", padx=5)

    # Checkbox for global fit (shared tau)
    ctk.CTkCheckBox(
        guess_row1,
        text="Global Fit (Shared Tau)",
        variable=app.analysis_vars["global_tau"]
    ).pack(side="left", padx=10)

    # Row 2: x0 and y0
    # TODO: x0 and y0 hould always be zero, consider removing them from panel
    guess_row2 = ctk.CTkFrame(inner, fg_color="transparent")
    guess_row2.pack(anchor="w", pady=5, padx=10)

    ctk.CTkLabel(guess_row2, text="x₀").pack(side="left", padx=5)
    ctk.CTkEntry(
        guess_row2, textvariable=app.analysis_vars['guess_x0'], width=80
    ).pack(side="left", padx=5)

    ctk.CTkLabel(guess_row2, text="y₀").pack(side="left", padx=5)
    ctk.CTkEntry(
        guess_row2, textvariable=app.analysis_vars['guess_y0'], width=80
    ).pack(side="left", padx=5)

    # --- Bounds for A and τ ---
    # FIXME: bounds should all be numbers, not strings
    ctk.CTkLabel(
        inner, text="Parameter Bounds",
        font=ctk.CTkFont(size=11, weight="bold")
    ).pack(anchor="w", padx=10, pady=(10, 0))

    bounds_toggle = ctk.CTkCheckBox(
        inner,
        text="Constrain A and τ",
        variable=app.analysis_vars["enable_bounds"]
    )
    bounds_toggle.pack(anchor="w", padx=15, pady=(0, 5))

    bounds_frame = ctk.CTkFrame(inner, fg_color="transparent")
    bounds_frame.pack(anchor="w", padx=10, pady=5)

    # A bounds
    ctk.CTkLabel(bounds_frame, text="A min").pack(side="left", padx=5)
    ctk.CTkEntry(
        bounds_frame, textvariable=app.analysis_vars['ampl_min'], width=80
    ).pack(side="left", padx=5)

    ctk.CTkLabel(bounds_frame, text="A max").pack(side="left", padx=5)
    ctk.CTkEntry(
        bounds_frame, textvariable=app.analysis_vars['ampl_max'], width=80
    ).pack(side="left", padx=5)

    # τ bounds
    tau_bounds_frame = ctk.CTkFrame(inner, fg_color="transparent")
    tau_bounds_frame.pack(anchor="w", padx=10, pady=20)

    ctk.CTkLabel(tau_bounds_frame, text="τ min (µs)").pack(side="left", padx=5)
    ctk.CTkEntry(
        tau_bounds_frame, textvariable=app.analysis_vars["tau_min"], width=80
    ).pack(side="left", padx=5)

    ctk.CTkLabel(tau_bounds_frame, text="τ max (µs)").pack(side="left", padx=5)
    ctk.CTkEntry(
        tau_bounds_frame, textvariable=app.analysis_vars["tau_max"], width=80
    ).pack(side="left", padx=5)

    return inner