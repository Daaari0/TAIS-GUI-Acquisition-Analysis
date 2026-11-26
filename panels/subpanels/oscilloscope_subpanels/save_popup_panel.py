# -*- coding: utf-8 -*-
"""
Created on Sat Dec 27 15:35:03 2025 / Fri May 22 20:27:33 2026

@author: dario
"""
# panels\subpanels\oscilloscope_subpanels\save_popup_panel.py


import os
import numpy as np
import customtkinter as ctk
from ..metadata_popup_panel import BaseMetadataPopup
from utils.functionality_manager import update_status
from logic.oscilloscope_acquisition.acquisition_manager import gather_data_n_parameters, save_data_csv, save_plot

def open_metadata_popup(app, oscilloscope_frame):
    update_status(app, 'oscilloscope', 'Saving data...', delay_ms=10) 
    
    popup = BaseMetadataPopup(
        parent_frame=oscilloscope_frame,
        app=app,
        title="Save data and info",
        header_text="Enter the information and save your data",
        filename_prefix="ScopeAcq"
    )
    
    def save_and_close():         
        if not app.output_folder:
            update_status(app, 'oscilloscope', '⚠️ Error: Select an output folder first!',tag='warning', delay_ms=5)
            return
            
        full_path = os.path.join(app.output_folder, app.filename_var.get())       
        data, acq_info = app.scope_results
        acq_parameters = gather_data_n_parameters(app, acq_info)
        
        # Save dataset woth parameters
        
        XStart, XStop, RecordLength, ValuesPerSample = acq_info
        time_array = np.linspace(XStart, XStop, int(RecordLength))
        save_data_csv(data, acq_parameters, x=time_array, save_time=True, path=full_path)

        
        if app.scope_vars["Save_img"].get():
            save_plot(app, app.scope_fig, full_path)
            
        popup.destroy()
        update_status(app, 'oscilloscope', f'File "{app.filename_var.get()}" saved.') 
               
    # Add unique Cancel button
    ctk.CTkButton(popup.btn_frame, text="Cancel", fg_color="red", hover_color="darkred", 
                  command=popup.destroy).pack(side="left", padx=25)
        
    # Add unique Save button
    ctk.CTkButton(popup.btn_frame, text="Save", fg_color="green", hover_color="darkgreen", 
                  command=save_and_close).pack(side="left", padx=(30,15))
    
    # Add unique Checkbox
    app.scope_vars["Save_img"] = ctk.BooleanVar(value=True)
    ctk.CTkCheckBox(popup.btn_frame, text="Save Image", variable=app.scope_vars["Save_img"]).pack(side="left", padx=5)