# -*- coding: utf-8 -*-
"""
Created on Tue Nov 25 15:01:28 2025

@author: Dario

# utils/plot_manager.py

- Manages matplotlib canvas, toolbar, navigation
"""

#utils/plot_manager.py


import os
import customtkinter as ctk
from tkinter import filedialog

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from utils.tooltip import Tooltip
from utils.file_manager import select_data_folder



def add_plot(app, panel, fig, replace=False):
    """Add a new matplotlib figure or replace the current one."""
    app.replace_mode = {}  # at app init
    # Store flag so show_plot knows whether to show buttons
    app.replace_mode[panel] = replace
    
    if replace:
        # Clear the old plot immediately
        if hasattr(app, "canvas_widget"):
            app.canvas_widget.get_tk_widget().destroy()

    if not hasattr(app, "plots"):
        app.plots = []
        app.current_plot = 0

    # Initialize the fig_orig_size dictionary  BEFORE the if-else block
    if not isinstance(getattr(app, "fig_orig_size", None), dict):
        app.fig_orig_size = {}


    if replace and app.plots:
        # overwrite the current plot
        app.plots[app.current_plot] = fig
        
        if panel not in ['stage', 'oscilloscope', 'tais']:
            # Store original size figure
            app.fig_orig_size[app.current_plot] = fig.get_size_inches().copy()
    else:
        # append as new
        app.plots.append(fig)
        app.current_plot = len(app.plots) - 1

        # if not hasattr(app, "fig_orig_size"):
        #     app.fig_orig_size = {}
        app.fig_orig_size[app.current_plot] = fig.get_size_inches().copy()
        
    #Send the figure to frame
    show_plot(app, panel, app.current_plot)
    


def show_plot(app, panel_name, index):
    fig = app.plots[index]

    # Clear old canvas
    if hasattr(app, "canvas_widget"):
        app.canvas_widget.get_tk_widget().destroy()
    
    fig.set_constrained_layout(True) 

    # Create new canvas
    app.canvas_widget = FigureCanvasTkAgg(fig, master=app.plot_frame[panel_name])
    app.canvas_widget.draw()
    

    # Always show the Matplotlib toolbar
    if not hasattr(app, "toolbar") or not app.toolbar.winfo_exists():
        app.toolbar = NavigationToolbar2Tk(app.canvas_widget, app.plot_frame[panel_name])
        app.toolbar.update()
        app.toolbar.pack()
    
    # Panel-specific replace mode
    panel_replace = app.replace_mode.get(panel_name, False)
    
    # Only hide your custom nav buttons when panel is in replace mode
    if not panel_replace:
        if not hasattr(app, "nav_frame") or not app.nav_frame.winfo_exists():
            build_nav_frame(app, panel_name)
        else:
            show_nav_frame(app)
    
        if not hasattr(app, "save_message"):
            app.save_message = ctk.CTkLabel(app.plot_frame[panel_name], text="", font=ctk.CTkFont(size=12))
            app.save_message.pack(pady=(5, 0))


    #the plot black area is app.plot_frame[panel_name]
    canvas = app.canvas_widget.get_tk_widget()
    canvas.pack(fill="both", expand=True, padx=10, pady=15) 


    
def build_nav_frame(app, panel_name):
    app.nav_frame = ctk.CTkFrame(app.plot_frame[panel_name], fg_color="transparent")
    app.nav_frame.pack(fill="x", pady=(2, 2))
    
    # LEFT SIDE BUTTONS (saving)
    app.nav_left_frame = ctk.CTkFrame(app.nav_frame, fg_color="transparent")
    app.nav_left_frame.pack(side="left", padx=10)

    left_btns = [
        ("💾", "Save current plot", lambda: save_current_plot(app)),
        ("🗃", "Save all plots", lambda: save_all_plots(app)),
    ]

    for symbol, tooltip_text, cmd in left_btns:
        btn = ctk.CTkButton(
            app.nav_left_frame,
            text=symbol,
            width=40,
            height=32,
            font=ctk.CTkFont(size=18),
            command=cmd
        )
        btn.pack(side="left", padx=6, pady=5)
        Tooltip(btn, tooltip_text)

    # CENTRAL BUTTONS (navigation)

    app.nav_central_frame = ctk.CTkFrame(app.nav_frame, fg_color="transparent")
    app.nav_central_frame.pack(side="left", padx=30)

    central_btns = [
        ("◀", "Previous plot", lambda: prev_plot(app, panel_name)),
        ("▶", "Next plot", lambda: next_plot(app, panel_name)),
        ]

    for symbol, tooltip_text, cmd in central_btns:
        btn = ctk.CTkButton(
            app.nav_central_frame,
            text=symbol,
            width=55,
            height=32,
            font=ctk.CTkFont(size=18),
            command=cmd
        )
        btn.pack(side="left", padx=6, pady=5)
        Tooltip(btn, tooltip_text)


    # RIGHT SIDE BUTTONS (deleting images)
    app.nav_right_frame = ctk.CTkFrame(app.nav_frame, fg_color="transparent")
    app.nav_right_frame.pack(side="right", padx=10)

    right_btns = [
        ("❌", "Delete current plot", lambda: delete_current_plot(app, panel_name)),
        ("🗑", "Delete all plots", lambda: delete_all_plots(app, panel_name)),
    ]

    for symbol, tooltip_text, cmd in right_btns:
        btn = ctk.CTkButton(
            app.nav_right_frame,
            text=symbol,
            width=40,
            height=32,
            font=ctk.CTkFont(size=18),
            command=cmd,
            fg_color="#8B0000",      # optional: dark red background
            hover_color="#B22222"    # optional: brighter red on hover
        )
        btn.pack(side="left", padx=6, pady=5)
        Tooltip(btn, tooltip_text)

def show_nav_frame(app):
    app.nav_frame.pack(fill="x", pady=(2, 2))
    
    app.nav_left_frame.pack(side="left", padx=10)
    app.nav_central_frame.pack(side="left", padx=30)    
    app.nav_right_frame.pack(side="right", padx=10)

    
def next_plot(app, panel_name):
    if app.plots:
        app.current_plot = (app.current_plot + 1) % len(app.plots)
        show_plot(app, panel_name, app.current_plot)


def prev_plot(app,panel_name):
    if app.plots:
        app.current_plot = (app.current_plot - 1) % len(app.plots)
        show_plot(app, panel_name, app.current_plot)



def save_current_plot(app):
    if not app.plots:
        return

    # Ask user for folder + filename in one dialog
    file_path = filedialog.asksaveasfilename(
        title="Save Current Plot",
        defaultextension=".png",
        filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
        initialfile="plot.png"
    )

    if not file_path:
        return  # user cancelled

    # app.plots[app.current_plot].savefig(file_path)
    fig = app.plots[app.current_plot]
    # Restore original size (in case GUI resized it)
    orig_size= app.fig_orig_size[app.current_plot] 
    fig.set_size_inches(orig_size) 
    
    # Save with original DPI and size
    fig.savefig(file_path, dpi=fig.dpi, bbox_inches="tight")
    


    if hasattr(app, "save_message"):
        app.save_message.configure(text=f"Saved: {os.path.basename(file_path)}")

def save_all_plots(app):
    if not app.plots:
        return

    folder, folder_name = select_data_folder(app)
    
    if not folder:
        return

    full_folder = os.path.join(folder, "Saved plots")
    os.makedirs(full_folder, exist_ok=True)

    for i, fig in enumerate(app.plots):
        # fig.savefig(os.path.join(full_folder, f"plot_{i}.png"))
        
        fullpath = os.path.join(full_folder, f"plot_{i}.png")
            
        # Restore original size (in case GUI resized it)
        orig_size = app.fig_orig_size[app.current_plot]  #note: can be like this as it wont appear in oscillsocope panel
        fig.set_size_inches(orig_size)
        
        # Save with original DPI and size
        fig.savefig(fullpath, dpi=fig.dpi, bbox_inches="tight")
        

        

    if hasattr(app, "save_message"):
        app.save_message.configure(
            text=f'💾 All plots saved to "Saved plots" in: {folder_name}'
        )

def delete_current_plot(app, panel_name):
    """Delete the currently displayed plot."""
    if not app.plots:
        return

    # Remove the figure
    del app.plots[app.current_plot]

    # If no plots left → clear canvas and reset state
    if not app.plots:
        if hasattr(app, "canvas_widget"):
            app.canvas_widget.get_tk_widget().destroy()
            del app.canvas_widget

        app.current_plot = 0

        # Clear toolbar and nav_frame if they exist
        if hasattr(app, "toolbar"):
            app.toolbar.destroy()
            del app.toolbar

        if hasattr(app, "nav_frame"):
            app.nav_frame.destroy()
            del app.nav_frame

        if hasattr(app, "save_message"):
            app.save_message.configure(text="All plots deleted.")

        return

    # Otherwise show the previous plot (or wrap)
    app.current_plot = max(0, app.current_plot - 1)
    show_plot(app, panel_name, app.current_plot)



def delete_all_plots(app, panel_name):
    """Delete all plots and clear the GUI."""
    app.plots = []
    app.current_plot = 0

    # Destroy canvas
    if hasattr(app, "canvas_widget"):
        app.canvas_widget.get_tk_widget().destroy()
        del app.canvas_widget

    # Destroy toolbar
    if hasattr(app, "toolbar"):
        app.toolbar.destroy()
        del app.toolbar

    # Destroy nav buttons
    if hasattr(app, "nav_frame"):
        app.nav_frame.destroy()
        del app.nav_frame

    # Clear message
    if hasattr(app, "save_message"):
        app.save_message.configure(text="All plots deleted.")
