# -*- coding: utf-8 -*-

# panels/analysis_panel.py


import queue
import customtkinter as ctk
# subpanels
from .subpanels.plot_run_btn import build_plot_panel#, set_button_to_stop
from .subpanels.analysis_subpanels.analysis_inputs import build_analysis_left_inputs
from .subpanels.analysis_subpanels.analysis_cutoff import build_cutoff_frame
#logic
from logic.analysis.thread_analysis import run_Analysis
# Safe drawing utility running strictly on the main thread loop
from logic.analysis.analysis_utils.plots_utils import plot_fit_results


class AnalysisPanel(ctk.CTkFrame):
    """Class-based Analysis Panel."""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        
        # Initialize thread-safe data pipeline
        self.app.plot_queue = queue.Queue()
        
        self.build_ui()
        
        # Start the background thread pipeline monitoring system
        self.poll_plot_queue()

    def rebuild(self):
        """Used after analysis to refresh the panel."""
        for w in self.winfo_children():
            w.destroy()
        self.build_ui()

    def poll_plot_queue(self):
        """Checks for new plots on the main thread every 10ms to show every single plot sequentially."""
        try:
            # Grab exactly ONE item from the queue per cycle instead of draining it.
            # This guarantees that every curve gets plotted on screen in order.
            item_to_plot = self.app.plot_queue.get_nowait()
        except queue.Empty:
            item_to_plot = None

        # Draw the item if "Show fit" checkbox is checked
        if item_to_plot and self.app.analysis_vars["show_fit"].get():
            p = item_to_plot["fit_params"]
            plot_fit_results(
                self.app, 
                item_to_plot["x_fit"], 
                item_to_plot["abs_fit"], 
                item_to_plot["file"], 
                p[0], p[1], p[2], p[3], 
                item_to_plot["r_squared"]
            )

        # Schedule the next check very quickly (10ms) to keep the animation smooth
        self.after(10, self.poll_plot_queue)

    def build_ui(self):
        app = self.app

        # Create variable store
        # app.analysis_vars = {} #initialized in dashboard
        
        # %% main frame
        
        # Scrollable container
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        frame = ctk.CTkFrame(scroll, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Title
        ctk.CTkLabel(
            frame,
            text="Analysis Panel",
            font=ctk.CTkFont(size=30, weight="bold")
        ).pack(pady=(5, 25))

        # --- Content frame: left inputs + right plot ---
        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.pack(fill="both", expand=True, pady=(0, 20))

        content.grid_columnconfigure(0, weight=0)   # left column fixed
        content.grid_columnconfigure(1, weight=1)   # right column expands
        
        # %% LEFT INPUT PANEL
        
        left_container = ctk.CTkFrame(content, fg_color="transparent")
        left_container.grid(row=0, column=0, sticky="nsw", padx=10, pady=0)
        
        # Fix width ONCE 
        left_container.configure(width=450, height= 850)
        left_container.grid_propagate(False)

        app.analysis_controls_frame = ctk.CTkFrame(left_container, fg_color="transparent")
        app.analysis_controls_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # create the subpanel for analysis inputs
        build_analysis_left_inputs(app, app.analysis_controls_frame)
        
        # create the subpanel for Cutoff 
        app.cutoff_frame = ctk.CTkFrame(left_container)
        app.cutoff_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        app.cutoff_frame.grid_remove()
        
        # Build its contents
        build_cutoff_frame(app)


                
        # %% RIGHT PLOT PANEL
        
        btn_row = build_plot_panel(app, content, panel= 'analysis',
                                          acq_logic=run_Analysis,
                                          btn_text = "Run Analysis" )

            
        # avoid that the frame adapt to its children
        app.plot_frame['analysis'].pack_propagate(False) 
      
        # Run button - reconfiguration of btn, to adapt the frame to have two buttons
        app.run_button['analysis'].pack(side='left', padx=10, pady=10)

        
        app.showfit_cb = ctk.CTkCheckBox(
            btn_row,
            text="Show fit",
            variable=app.analysis_vars["show_fit"]
        )
        app.showfit_cb.pack(side="left", padx=10)