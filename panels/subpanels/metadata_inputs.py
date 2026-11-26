# -*- coding: utf-8 -*-
"""
Created on Fri Dec 26 10:01:02 2025

@author: dario
"""

# panels/subpanels/metadata_inputs.py

import customtkinter as ctk

def add_metadata(app, parent_frame, frame_title=''):
    # --- Metadata block ---
    meta_frame = ctk.CTkFrame(parent_frame)

    meta_frame.pack(fill="x", pady=(0, 0), ipady=10)

    meta_frame.grid_columnconfigure(0, weight=1)
    meta_frame.grid_columnconfigure(1, weight=1)

    # --- Metadata  section Title ---
    if frame_title:
        ctk.CTkLabel(
            meta_frame,
            text=frame_title,
            font=ctk.CTkFont(size=22, weight="bold")
        ).grid(row=0, column=0, columnspan=2, pady=(15, 10), sticky="new")


    left_meta = ctk.CTkFrame(meta_frame, fg_color="transparent")
    # left_meta.grid(row=0, column=0, padx=20, sticky="nw")
    left_meta.grid(row=1, column=0, padx=20, sticky="nw")


    right_meta = ctk.CTkFrame(meta_frame, fg_color="transparent")
    # right_meta.grid(row=0, column=1, padx=20, sticky="ne")
    right_meta.grid(row=1, column=1, padx=20, sticky="ne")


    METADATA_LABELS = {"sample": "Sample",
                        "solvent": "Solvent",
                        "gas": "Gas",
                        "temperature": "Temperature",
                        "absorbance_at_pump_wl": "Absorbance @ pump WL",
                        "pump_wavelength_nm": "Pump Wavelength (nm)",
                        "probe_wavelength_nm": "Probe Wavelength (nm)",
                        "comments": "Comments",
                    }
    
    # Metadata LEFT COLUMN
    for i, key in enumerate(["sample", "solvent", "gas", "temperature"]):
        ctk.CTkLabel(left_meta, text=METADATA_LABELS[key]).grid(
            row=i*2, column=0, sticky="w"
        )
        ctk.CTkEntry(left_meta, textvariable=app.metadata_vars[key]).grid(
            row=i*2+1, column=0, sticky="ew"
        )
            
    # Metadata RIGHT COLUMN
    for i, key in enumerate(["absorbance_at_pump_wl",
                            "pump_wavelength_nm",
                            "probe_wavelength_nm",]):
        ctk.CTkLabel(right_meta, text=METADATA_LABELS[key]).grid(
            row=i*2, column=0, sticky="w"
        )
        ctk.CTkEntry(right_meta, textvariable=app.metadata_vars[key]).grid(
            row=i*2+1, column=0, sticky="ew"
        )

    # Metadata COMMENT
    ctk.CTkLabel(meta_frame, text="Comment").grid(
        # row=1, column=0, columnspan=2, sticky="w", padx=20, pady=(15, 0)        )
        row=2, column=0, columnspan=2, sticky="w", padx=20, pady=(15, 0)        )

    ctk.CTkEntry(meta_frame, textvariable=app.metadata_vars["comments"]).grid(
        # row=2, column=0, columnspan=2, sticky="ew", padx=20, pady=2        )
        row=3, column=0, columnspan=2, sticky="ew", padx=20, pady=2        )

    
    return meta_frame