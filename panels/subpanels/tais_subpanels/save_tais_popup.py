# -*- coding: utf-8 -*-

# panels\subpanels\tais_subpanels\save_tais_panel.py


import customtkinter as ctk
from ..metadata_popup_panel import BaseMetadataPopup
from utils.functionality_manager import update_status

def open_metadata_popup(app, tais_frame, resume_event):
    update_status(app, 'tais', 'Configuring save path...', delay_ms=10)

    # Re-fetch previous scan settings safely to pre-fill standard path tracks
    initial_folder = str(app.tais_vars["save_folder"].get())
    if initial_folder:
        app.output_folder = initial_folder

    popup = BaseMetadataPopup(
        parent_frame=tais_frame,
        app=app,
        title="Sample and Measurement Conditions",
        header_text="Enter Sample Information & Output Destination",
        filename_prefix="TAIS"
    )

    # Intercept system "X" frame drop buttons to prevent background thread lockups
    def on_close():
        app.tais_vars["save_data"].set(False)
        resume_event.set()
        popup.destroy()
        update_status(app, 'tais', 'Scan Aborted by user.', delay_ms=0.5)

    popup.protocol("WM_DELETE_WINDOW", on_close)

    def cancel():
        app.tais_vars["save_data"].set(False)
        resume_event.set()
        popup.destroy()
        update_status(app, 'tais', 'Scan running (Data Saving Disabled)')

    def confirm_and_start():
        if not app.output_folder or app.output_folder == '':
            update_status(app, 'tais', '⚠️ Error: Please select an output folder first!',tag='warning', delay_ms=5)
            return
            
        app.tais_vars["save_folder"].set(app.output_folder)
        app.tais_vars["save_data"].set(True)
        
        resume_event.set()
        popup.destroy()
        update_status(app, 'tais', 'Parameters locked. Starting TAIS Acquisition...', delay_ms=200)
               
    # Add custom Continue without Saving button
    ctk.CTkButton(popup.btn_frame, text="Continue without Saving", fg_color="red", hover_color="darkred", 
                  command=cancel).pack(side="left", padx=15)
        
    # Add custom Save & Continue button
    ctk.CTkButton(popup.btn_frame, text="Save & Continue", fg_color="green", hover_color="darkgreen", 
                  command=confirm_and_start).pack(side="left", padx=15)
    
    # Add context variable checkbox tracking global TAIS dictionaries
    ctk.CTkCheckBox(popup.btn_frame, text="Save Plot Images", variable=app.tais_vars["save_raw_plot"]).pack(side="left", padx=10)