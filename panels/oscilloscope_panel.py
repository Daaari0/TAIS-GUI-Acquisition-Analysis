# -*- coding: utf-8 -*-

# panels/oscilloscope_panel.py


import customtkinter as ctk

#subpanels
from .subpanels.plot_run_btn import build_plot_panel                                   
from .subpanels.oscilloscope_subpanels.expanded_settings import expanded_settings
from .subpanels.oscilloscope_subpanels.collapsed_settings import  collased_settings
from .subpanels.oscilloscope_subpanels.save_popup_panel import open_metadata_popup

#logic 
# This is the function called by the run-btn in the GUI
from logic.oscilloscope_acquisition.thread_scope_acq import run_scope_acquisition


def collapse_settings_if_expanded(app):
    # Only collapse if the expanded frame is currently visible
    if app.expanded_frame.winfo_ismapped():
        app.expanded_frame.pack_forget()
        app.collapsed_frame.pack(fill="x", pady=(0, 10))

        # Update button text
        app.expand_btn.configure(text="Expand settings")
        
def toggle_settings(app, expanded_frame, collapsed_frame):            
    if expanded_frame.winfo_ismapped(): 
        # Expanded to collapse
        expanded_frame.pack_forget()
        collapsed_frame.pack(fill="x", pady=(0, 10)) 
                       
        #repurpose button
        app.expand_btn.configure(text="Expand settings") 

    else: 
        # Collapsed to expand
        collapsed_frame.pack_forget() 
        expanded_frame.pack(fill="x", pady=(0, 10)) 

        #repurpose button
        app.expand_btn.configure(text="Collapse settings")

# %% Panel

class OscilloscopePanel(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.build_ui()
        
        
    def rebuild(self):
        """Use to refresh the panel."""
        for w in self.winfo_children():
            w.destroy()
        self.build_ui()

    def build_ui(self):
        app = self.app
        #Flag attribute to control buttons behavior
        app.stop_requested = False

        #%% Main Frame
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        frame = ctk.CTkFrame(scroll, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        ctk.CTkLabel(
            frame,
            text="Oscilloscope Control / LFP",
            font=ctk.CTkFont(size=30, weight="bold")
        ).pack(pady=(5, 25))

        # --- Content frame: left inputs + right plot ---
        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.pack(fill="both", expand=True, pady=(0, 20))

        content.grid_columnconfigure(0, weight=0)
        content.grid_columnconfigure(1, weight=1)

        #%% LEFT SIDE
       
        left = ctk.CTkFrame(content, fg_color="transparent")      
        left.grid(row=0, column=0, sticky="n", padx=10, pady=10) #pady 10 like right side
        

        # === Create expand / collaps settings ===

        # crete expanded settings frame-block  
        app.expanded_frame = ctk.CTkFrame(left,
                                      corner_radius=8,
                                      border_width=1,
                                      border_color=("gray80", "gray25") )# (Light mode color, Dark mode color)))
        
        # crete collapsed settings frame-block 
        app.collapsed_frame = ctk.CTkFrame(left,
                                      corner_radius=8,
                                      border_width=1,
                                      border_color=("gray80", "gray25") )# (Light mode color, Dark mode color)))
        
        # Crete the settings-subpanels but dont show them yet
        expanded_settings(app, app.expanded_frame)
        collased_settings(app, app.collapsed_frame)
        
            
        # Expand button
        app.expand_btn = ctk.CTkButton(left,
                                        text= 'Expand settings',
                                        command=lambda: toggle_settings(app, app.expanded_frame, app.collapsed_frame), 
                                        fg_color= ctk.ThemeManager.theme["CTkButton"]["fg_color"],
                                        hover_color=ctk.ThemeManager.theme["CTkButton"]["hover_color"],
                                        )

        app.expand_btn.pack(side='top',anchor="w", pady=(0, 10))
        
        app.collapsed_frame.pack(fill="x", pady=(0, 10)) #uncommented to show the frame at start
        

        #%% RIGHT SIDE      
        btn_row = build_plot_panel(app, content, panel= 'oscilloscope',
                                          acq_logic=run_scope_acquisition)
        
        app.plot_frame['oscilloscope'].pack_propagate(False)

        
        # Run button - reconfiguration of btn, to adapt the frame to have two buttons
        app.run_button['oscilloscope'].pack(side='left', padx=10, pady=10)
        
        
        # Save button
        app.scope_save_button = ctk.CTkButton(btn_row,
                                        text= 'Save',
                                        command=lambda: open_metadata_popup(app,app.panel_container), 
                                        fg_color="gray", hover_color="darkgray",
                                        state= 'disabled',
                                        )

        app.scope_save_button.pack(side = 'left' , padx=(40,10),  pady=10)
        
        