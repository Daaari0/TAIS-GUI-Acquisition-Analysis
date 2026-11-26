# -*- coding: utf-8 -*-
"""
Created on Sat Jan  3 14:20:36 2026

@author: dario
"""
# panels\subpanels\analysis_subpanels\analysis_cutoff.py

import customtkinter as ctk
from utils.widget import build_numeric_input 
from logic.analysis.cutoff_matrices import apply_cutoff
from logic.analysis.analysis_pipeline import save_analysis_outputs



def build_cutoff_frame(app):
    app.output_folder_label_text = ''
    
    #Inner frame for centering 
    inner = ctk.CTkFrame(app.cutoff_frame, fg_color="transparent")
    inner.pack(anchor="center", pady=20)   
    

    ctk.CTkLabel(inner, text="Cutoff Processing",
                 font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(5, 10))


    # --- Lower limit ---
    lower_frame = ctk.CTkFrame(inner, fg_color="transparent")
    lower_frame.pack(anchor="w", pady=10, padx=10)
    
    ctk.CTkLabel(
        lower_frame,
        text="Lower limit",
        anchor="w",
        justify="left"
    ).pack(side="left", padx=(0, 10))
    
    lower_widget, _ = build_numeric_input(
        parent=lower_frame,
        var=app.analysis_vars['ampl_lower_limit'],
        step=1e-5,
        width=80
    )
    lower_widget.pack(side="left")
    
    # --- Upper limit ---
    upper_frame = ctk.CTkFrame(inner, fg_color="transparent")
    upper_frame.pack(anchor="w", pady=10, padx=10)
    
    ctk.CTkLabel(
        upper_frame,
        text="Upper limit",
        anchor="w",
        justify="left"
    ).pack(side="left", padx=(0, 10))
    
    upper_widget, _ = build_numeric_input(
        parent=upper_frame,
        var=app.analysis_vars['ampl_upper_limit'],
        step=1e-5,
        width=80
    )
    upper_widget.pack(side="left")
    
    
    # Apply Cutoff button
    ctk.CTkButton(
        inner,
        text="Apply cutoff",
        command=lambda: apply_cutoff(app)
    ).pack(pady=20)
    
    
    
    
    # separator
    ctk.CTkFrame(inner, height=2, fg_color="#444444").pack(
        fill="x", padx=10, pady=20
    )
    
    

    # Save TXT outputs button                 
    ctk.CTkButton(
        inner,
        text="Save Outputs",
        command=lambda: save_analysis_outputs(app)
    ).pack(pady=10)
    