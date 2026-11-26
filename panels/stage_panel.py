# -*- coding: utf-8 -*-
"""
Created on Sun May 24 11:44:43 2026

@author: dario
"""

# panels/stage_panel.py

import customtkinter as ctk
from matplotlib.figure import Figure

from .subpanels.plot_run_btn import build_plot_panel

from utils.functionality_manager import freeze_panel, unfreeze_panel
from utils.plot_manager import add_plot


def create_stage_plot(app):
    """Create a plot showing the stage grid and current position."""
    
    # Read limits from app.stage_limits (assumed set at initialization), with fallback = 13
    x_max = app.stage_limits.get("x", 13) +0.5 #adds 0.5 to make the visualization easier
    z_max = app.stage_limits.get("z", 13) +0.5
    # x_max = z_max = 13

    # Read current position from app.stage_vars
    try:
        x_pos = float(app.stage_vars["x"].get())
    except Exception:
        x_pos = 0.0

    try:
        z_pos = float(app.stage_vars["z"].get())
    except Exception:
        z_pos = 0.0

    # Create figure
    fig = Figure(figsize=(6, 4))

    ax = fig.add_subplot(111)
    
    # Configure grid
    ax.set_xlim(-0.5, x_max)
    ax.set_ylim(-0.5, z_max)
    ax.set_xlabel("X Position (mm)")
    ax.set_ylabel("Z Position (mm)")
    # Add grid lines
    ax.set_title("Stage Position Grid")
    ax.grid(True, linestyle="--", linewidth=0.5, alpha=0.7)

    # Plot current position as theme-colored dot
    ax.plot(
        x_pos, z_pos,
        marker="o",
        markersize=6,
        color=app.pop_colour(app.base_colors, 0.5),
        label="Current Position"
    )
    ax.legend(loc="upper right", fontsize=8)

    return fig


class StagePanel(ctk.CTkFrame):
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

        # # Initialize vars, done in dashboard
        # app.stage_vars = {
        #     "speed": ctk.StringVar(value="50000"),
        #     'x': ctk.StringVar(value="0.00"),
        #     'z': ctk.StringVar(value="13.00"),
        #     # Initialize COM port variable with the existing app value as default string
        #     "com_port_var": ctk.StringVar(value=str(getattr(app, "com_port", "3")))
        #     }


        # %% main frame

        # Scrollable container
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        # Main content split
        frame = ctk.CTkFrame(scroll, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)
        

        # --- Content frame: left inputs + right plot ---
        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20,pady=(60, 20))

        content.grid_columnconfigure(0, weight=0)   
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)  #  Forces row 0 to stretch vertically
        
        #%% LEFT SIDE
        
        left_container = ctk.CTkFrame(content,
                                      corner_radius=8,
                                      border_width=1,
                                      border_color=("gray80", "gray25") )# (Light mode color, Dark mode color))
        left_container.grid(row=0, column=0, sticky="n", padx=20, pady=10)
        
        # Title
        ctk.CTkLabel(
            left_container,
            text="Stage Control",
            font=ctk.CTkFont(size=30, weight="bold")
        ).pack(pady=(10, 25))

                
        # COM Port (read-only display)
        com_frame = ctk.CTkFrame(left_container, fg_color="transparent")
        com_frame.pack(pady=5)

        #  create a specific text variable to let push live changes to this label
        app.com_port_display_var = ctk.StringVar(value=f"Stage Connected\nto COM{app.com_port}")

        ctk.CTkLabel(
            com_frame,
            textvariable=app.com_port_display_var,
            font=ctk.CTkFont(size=14)
        ).pack(pady=(5, 15))



        # Speed + Move button
        speed_frame = ctk.CTkFrame(left_container,
                                   fg_color="transparent")
        speed_frame.pack(padx=15, pady=(20, 30))

        ctk.CTkLabel(speed_frame,
                     text="Speed",
                     font=ctk.CTkFont(size=15, weight="bold")
                     ).grid(row=0, column=0, padx=5)
        ctk.CTkEntry(speed_frame, textvariable=app.stage_vars["speed"], width=80).grid(
            row=0, column=1, padx=5
        )

        # --- Speed units ---
        units_label = ctk.CTkLabel(
            left_container,
            text="Pulses per second",
            font=ctk.CTkFont(size=13, weight="normal")
        )
        units_label.pack(anchor="w", pady=(0, 5), padx=17)


        ctk.CTkButton(
            speed_frame,
            text="Move Stage",
            fg_color=app.pop_colour(app.base_colors, 1.5),
            hover_color=app.pop_colour(app.base_colors, 0.5),
            command=lambda: move_stage_absolute(app)
        ).grid(row=0, column=2, padx=10)

        # X axis controls
        x_frame = ctk.CTkFrame(left_container, fg_color="transparent")
        x_frame.pack(pady=(20, 20))

        ctk.CTkLabel(x_frame, text="X Position (mm)",
                     font=ctk.CTkFont(size=15, weight="bold")
                     ).grid( row=0, column=0, columnspan=3, pady=(0, 5)
        )

        ctk.CTkButton(
            x_frame, text="-X", width=60,
            command=lambda: move_stage(app, "x", -1)
        ).grid(row=1, column=0, padx=5)

        ctk.CTkEntry(x_frame, textvariable=app.stage_vars["x"], width=80).grid(
            row=1, column=1, padx=5
        )

        ctk.CTkButton(
            x_frame, text="+X", width=60,
            command=lambda: move_stage(app, "x", +1)
        ).grid(row=1, column=2, padx=5)

        # Z axis controls
        z_frame = ctk.CTkFrame(left_container, fg_color="transparent")
        z_frame.pack(pady=20)

        ctk.CTkLabel(z_frame, text="Z Position (mm)",
                     font=ctk.CTkFont(size=15, weight="bold")
                     ).grid( row=0, column=0, columnspan=3, pady=(0, 5)
        )

        ctk.CTkButton(
            z_frame, text="-Z", width=60,
            command=lambda: move_stage(app, "z", -1)
        ).grid(row=1, column=0, padx=5)

        ctk.CTkEntry(z_frame, textvariable=app.stage_vars["z"], width=80).grid(
            row=1, column=1, padx=5
        )

        ctk.CTkButton(
            z_frame, text="+Z", width=60,
            command=lambda: move_stage(app, "z", +1)
        ).grid(row=1, column=2, padx=5)

        #%% RIGHT SIDE

        def placeholder():
            pass
        
        build_plot_panel(app, content, panel= 'stage',
                         acq_logic = lambda: placeholder)

        
        # avoid that the frame adapt to its children
        app.plot_frame['stage'].pack_propagate(False)
        
        # Hide unused button
        app.run_button['stage'].pack_forget()



# MOVEMENT FUNCTIONS 
def move_stage(app, axis, step):
    """Increment stage position variables and send command to hardware."""
    freeze_panel(app.panel_container)

    try:
        x_pos = float(app.stage_vars["x"].get())
    except ValueError:
        x_pos = 0.0

    try:
        z_pos = float(app.stage_vars["z"].get())
    except ValueError:
        z_pos = 0.0

    try:
        current = float(app.stage_vars[axis].get())
    except ValueError:
        current = 0.0

    new_pos = current + step
    
    # Limits definition: lower hardcoded to zero, the upper comes from calibration
    lower, upper = 0.0, app.stage_limits.get(axis, float("inf"))
    # lower, upper = 0.0, 13
    
    # Enforce limits
    # new_pos = max(lower, min(new_pos, upper)) #TODO: should be equivalent to the following
    if new_pos < lower:
        new_pos = lower
    elif new_pos > upper:
        new_pos = upper
        
    app.stage_vars[axis].set(f"{new_pos:.3f}")
    print(f"Stage moved: {axis} = {new_pos}")

    if axis.lower()=='x':
        x_pos = new_pos 
    else:
        z_pos = new_pos

    # send relative move command to hardware
    speed = int(app.stage_vars["speed"].get())
    app.StageController.move_axes(x_pos, z_pos, speed) #speed in pulses

    fig = create_stage_plot(app)
    
    unfreeze_panel(app.panel_container)

    
    add_plot(app, panel='stage', fig=fig, replace=True)    


def move_stage_absolute(app):
    """Move stage to absolute (X,Z) position from entry fields."""
    freeze_panel(app.panel_container)

    try:
        x_pos = float(app.stage_vars["x"].get())
    except ValueError:
        x_pos = 0.0

    try:
        z_pos = float(app.stage_vars["z"].get())
    except ValueError:
        z_pos = 0.0

    # x_pos = max(0.0, min(x_pos, app.stage_limits.get("x", x_pos))) #this lines also enforce limits
    # z_pos = max(0.0, min(z_pos, app.stage_limits.get("z", z_pos)))
    
    # Enforce limits directly
    if x_pos < 0.0:
        x_pos = 0.0
    if "x" in app.stage_limits and x_pos > app.stage_limits["x"]:
        x_pos = app.stage_limits["x"]

    if z_pos < 0.0:
        z_pos = 0.0
    if "z" in app.stage_limits and z_pos > app.stage_limits["z"]:
        z_pos = app.stage_limits["z"]

    # Update entries with clean formatting
    app.stage_vars["x"].set(f"{x_pos:.3f}")
    app.stage_vars["z"].set(f"{z_pos:.3f}")
    
    print(f"Stage moved to absolute position: X={x_pos}, Z={z_pos}")

    # send absolute move command to hardware    
    speed = int(app.stage_vars["speed"].get())
    app.StageController.move_axes(x_pos, z_pos, speed)

    fig = create_stage_plot(app)

    unfreeze_panel(app.panel_container)

    add_plot(app,  panel='stage', fig=fig, replace=True)