# panels/tais_panel.py

import customtkinter as ctk

#utils
from utils.widget import build_numeric_input

#logic
from logic.tais_acquisition.grid_calculation import update_scan_info
from logic.tais_acquisition.thread_tais_acq import run_tais_acquisition

#subpanels
from .subpanels.plot_run_btn import build_plot_panel


def handle_live_typing(app, var, box):
    """Fires continuously on keystroke. Updates calculations without trapping user."""
    try:
        # Check if the current value is a valid float
        float(var.get())
        # If valid, update the grid display metrics dynamically
        update_scan_info(app, box)
    except ValueError:
        # Safely pass over intermediate blank or partial states while typing
        pass


def clamp_and_format_on_leave(event, app, var, box, min_val, max_val):
    """Fires ONLY when user clicks away (FocusOut). Enforces boundaries cleanly."""
    try:
        value = float(var.get())
    except ValueError:
        value = min_val  # Fallback value if field is left completely empty

    # Enforce bounds
    if value < min_val:
        print(f'Value too low, autoset to {min_val}')
        value = min_val
    elif value > max_val:
        print(f'Value too high, autoset to {max_val}')
        value = max_val

    # Set variable with clean string formatting
    var.set(f"{value:.3f}")
    
    # Force a final valid recalculation check
    update_scan_info(app, box)


class TAISAcquisitionPanel(ctk.CTkFrame):
    """Class-based TAIS Panel."""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        # Building the panel
        self.build_ui()

                
        
    def rebuild(self):
        """Use to refresh the panel."""
        for w in self.winfo_children():
            w.destroy()
        self.build_ui()
        
    def build_ui(self):
        app = self.app


        # --- Scrollable container ---
        scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True)

        # --- Main container ---
        frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        # --- Title ---
        ctk.CTkLabel(
            frame,
            text="TAIS Acquisition Control",
            font=ctk.CTkFont(size=30, weight="bold")
        ).pack(pady=(5, 25))

        # --- Content container (left inputs + right plot) ---
        content_frame = ctk.CTkFrame(frame, fg_color="transparent")
        content_frame.pack(fill="both", padx=10, pady=10)

        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)

        
# %%    # LEFT PANEL (inputs + metadata)

        inputs_frame = ctk.CTkFrame(content_frame, fg_color="transparent") #This frame give a darker background behind the inputs blocks
        inputs_frame.grid(row=0, column=0, padx=10, pady=0, sticky="n")

        # Acquisition inputs cluster
        acq_frame = ctk.CTkFrame(inputs_frame,
                                      corner_radius=8,
                                      border_width=1,
                                      border_color=("gray80", "gray25") )# (Light mode color, Dark mode color)))

        # --- Stage coordinates section Title ---
        ctk.CTkLabel(
            acq_frame,
            text="Stage Coordinates for acq.",
            font=ctk.CTkFont(size=22, weight="bold")
        ).pack(pady=10)

        acq_frame.pack(fill="x", padx=5, pady=(10,20))


        # --- Scan info box ---
        app.scan_info_box = ctk.CTkTextbox(
            acq_frame,
            width=200,
            height=60,
            state="disabled",
            font=ctk.CTkFont(size=16)
        )

        # ---------------- X inputs ----------------
        x_labels = {'x1': 'x1', 'x2': 'x2', 'x_step': 'Δx'}
        
        x_frame = ctk.CTkFrame(acq_frame, fg_color="transparent")
        x_frame.pack(anchor="w", padx=5, pady=5)
        
        for key in x_labels:
            subframe = ctk.CTkFrame(x_frame, fg_color="transparent")
            subframe.pack(side="left", padx=10)
        
            ctk.CTkLabel(
                subframe,
                text=x_labels[key],
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w",
                justify="left"
            ).pack(anchor="w", padx=5)
        
            # Keeping the exact original unpack assignment layout intact
            input_frame, input_elements_list = build_numeric_input(
                parent=subframe,
                var=app.tais_vars[key],
                step=0.005,
                width=55
            )
            input_frame.pack()
        
            # Find the actual Entry widget inside input_frame to safely attach the event listener
            entry_widget = None
            for child in input_frame.winfo_children():
                if isinstance(child, ctk.CTkEntry):
                    entry_widget = child
                    break
            
            # TRACE-BASED UPDATE (fires on typing + ▲▼ buttons)
            var = app.tais_vars[key]
            max_limit_x = app.stage_limits.get('x', 13.0)

            var.trace_add("write",
                        lambda *args, v=var, box=app.scan_info_box:
                        handle_live_typing(app, v, box))
            
            # FOCUS OUT CLAMPING (Safely attached if the entry widget was successfully located)
            if entry_widget is not None:
                entry_widget.bind("<FocusOut>", 
                            lambda event, v=var, box=app.scan_info_box, mn=0.0, mx=max_limit_x: 
                            clamp_and_format_on_leave(event, app, v, box, mn, mx))

        
        # ---------------- Z inputs ----------------
        z_labels = {'z1': 'z1', 'z2': 'z2', 'z_step': 'Δz'}
        
        z_frame = ctk.CTkFrame(acq_frame, fg_color="transparent")
        z_frame.pack(anchor="w", padx=5, pady=(10, 15))
        
        for key in z_labels:
            subframe = ctk.CTkFrame(z_frame, fg_color="transparent")
            subframe.pack(side="left", padx=10)
        
            ctk.CTkLabel(
                subframe,
                text=z_labels[key],
                font=ctk.CTkFont(size=15, weight="bold"),
                anchor="w",
                justify="left"
            ).pack(anchor="w", padx=5)
        
            # Keeping the exact original unpack assignment layout intact
            input_frame, input_elements_list = build_numeric_input(
                parent=subframe,
                var=app.tais_vars[key],
                step=0.005,
                width=55
            )
            input_frame.pack()
        
            # Find the actual Entry widget inside input_frame to safely attach the event listener
            entry_widget = None
            for child in input_frame.winfo_children():
                if isinstance(child, ctk.CTkEntry):
                    entry_widget = child
                    break
        
            # TRACE-BASED UPDATE
            var = app.tais_vars[key]
            max_limit_z = app.stage_limits.get('z', 13.0)

            var.trace_add("write",
                        lambda *args, v=var, box=app.scan_info_box:
                        handle_live_typing(app, v, box))
            
            # FOCUS OUT CLAMPING (Safely attached if the entry widget was successfully located)
            if entry_widget is not None:
                entry_widget.bind("<FocusOut>", 
                            lambda event, v=var, box=app.scan_info_box, mn=0.0, mx=max_limit_z: 
                            clamp_and_format_on_leave(event, app, v, box, mn, mx))


        # --- Add the "Positions in mm" label after X and Z inputs ---
        units_label = ctk.CTkLabel(
            acq_frame,
            text="Coordinates values in mm",
            font=ctk.CTkFont(size=13, weight="normal")
        )
        # Packed right before the box, maintaining right alignment ("e")
        units_label.pack(anchor="e", pady=10, padx=17)

        # Display pixels and time acquisition
        app.scan_info_box.pack(fill='x', padx=10, pady=(10, 15))

        # Updates the info box at startup
        update_scan_info(app, app.scan_info_box)


        #%% # RIGHT PANEL (plot + status + run button)

        # RIGHT SIDE
        build_plot_panel(app, content_frame, panel= 'tais',
                         acq_logic=run_tais_acquisition, 
                         btn_text='Run TAIS Acq.')

        app.plot_frame['tais'].pack_propagate(False)


        #%% Progress Bar created only for tais panel in build_plot_panel
        # app.tais_progressbar = progress