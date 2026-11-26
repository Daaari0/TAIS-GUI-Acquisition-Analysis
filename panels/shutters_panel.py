# -*- coding: utf-8 -*-

# panels/shutters_panel.py


import customtkinter as ctk
from instruments_connection.shutters import shutter 
    
def toggle_shutter(app, shutter_name):
    """Handle shutter toggle."""

    # Get current state of the requested shutter
    state = app.shutters_vars[shutter_name].get()
    print(f"{shutter_name} set to {'OPEN' if state else 'CLOSED'}")

    # Access the corresponding UI LED indicator widget
    badge_widget = app.shutters_vars[f"{shutter_name}_LED"]
    # Update UI badge text and colors based on the state
    if state:
        badge_widget.configure(
            text="OPEN",
            text_color=("#1b5e20", "#44ff44"),  
            fg_color=("#c8e6c9", "#1e3d1e")   
        )
    else:
        badge_widget.configure(
            text="CLOSED",
            text_color=("#b71c1c", "#ff4444"),  
            fg_color=("#ffcdd2", "#3d2222")   
        )
    # Send the physical command to the hardware shutter
    shutter(app, shutter_name, status="ON" if state else "OFF")


class ShuttersPanel(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.build_ui()
    
    def rebuild(self):
        """Used after analysis to refresh the panel."""
        for w in self.winfo_children():
            w.destroy()
        self.build_ui()

    def build_ui(self):
        app = self.app

        # Standard CTkFrame replacing the scrollable frame to eliminate the scrollbar
        container_frame = ctk.CTkFrame(self, fg_color="transparent")
        container_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        ctk.CTkLabel(
            container_frame,
            text="Shutter Control",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=(25, 15))

        # Dynamic Card Component
        card_frame = ctk.CTkFrame(
            container_frame, 
            fg_color=("gray90", "gray16"), 
            corner_radius=8, 
            border_width=1, 
            border_color=("gray80", "gray25")
        )
        card_frame.pack(padx=30, pady=(15, 25), ipady=10, fill="x")
        
        # --- GRID STRUCTURE FOR CENTER ALIGNMENT ---
        # Columns 0 and 3 act as spring-loaded margins pushing elements inward
        card_frame.grid_columnconfigure(0, weight=1)
        card_frame.grid_columnconfigure(1, weight=0)  # For switches
        card_frame.grid_columnconfigure(2, weight=0)  # For badges
        card_frame.grid_columnconfigure(3, weight=1)
        
        # --- Row 0: Probe CW laser ---
        probe_state = app.shutters_vars["Probe"].get()
        
        ctk.CTkSwitch(
            card_frame,
            text="Probe CW laser",
            font=ctk.CTkFont(size=15, weight="bold"),
            variable=app.shutters_vars["Probe"],
            progress_color="green",
            command=lambda: toggle_shutter(app, "Probe")
        ).grid(row=0, column=1, padx=(20, 40), pady=15, sticky="w")
        
        app.shutters_vars["Probe_LED"] = ctk.CTkLabel(
            card_frame,
            text="OPEN" if probe_state else "CLOSED",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("#1b5e20", "#44ff44") if probe_state else ("#b71c1c", "#ff4444"),
            fg_color=("#c8e6c9", "#1e3d1e") if probe_state else ("#ffcdd2", "#3d2222"),
            corner_radius=4,
            width=70,
            height=26
        )
        app.shutters_vars["Probe_LED"].grid(row=0, column=2, padx=20, pady=15, sticky="w")
        
        # --- Row 1: Pump Hz laser ---
        pump_state = app.shutters_vars["Pump"].get()
        
        ctk.CTkSwitch(
            card_frame,
            text="Pump Hz laser",
            font=ctk.CTkFont(size=15, weight="bold"),
            variable=app.shutters_vars["Pump"],
            progress_color="green",
            command=lambda: toggle_shutter(app, "Pump")
        ).grid(row=1, column=1, padx=(20, 40), pady=(0, 15), sticky="w")
        
        app.shutters_vars["Pump_LED"] = ctk.CTkLabel(
            card_frame,
            text="OPEN" if pump_state else "CLOSED",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=("#1b5e20", "#44ff44") if pump_state else ("#b71c1c", "#ff4444"),
            fg_color=("#c8e6c9", "#1e3d1e") if pump_state else ("#ffcdd2", "#3d2222"),
            corner_radius=4,
            width=70,
            height=26
        )
        app.shutters_vars["Pump_LED"].grid(row=1, column=2, padx=20, pady=(0, 15), sticky="w")