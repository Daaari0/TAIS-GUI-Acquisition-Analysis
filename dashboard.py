# -*- coding: utf-8 -*-
"""
Created on Mon May 25 19:53:32 2026

@author: dario
"""

# .\dashboard.py

import os
import time
import threading

import customtkinter as ctk
from PIL import Image

# Import panel classes
from panels.oscilloscope_panel import OscilloscopePanel
from panels.stage_panel import StagePanel
from panels.shutters_panel import ShuttersPanel
from panels.tais_panel import TAISAcquisitionPanel
from panels.analysis_panel import AnalysisPanel

# Import functions
from utils.theme_utils import adjust_brightness
from utils.last_setup_manager import save_last_setup, load_last_setup
from utils.branding import add_branding, clear_branding, clear_footer, add_footer
from utils.functionality_manager import unfreeze_panel

#Instruments drivers
from instruments_connection.shutters import initialize_shutters, shutter
from instruments_connection.stage import initialize_stage
from instruments_connection.oscilloscope import connect_and_initialize
from instruments_connection.RnS_scope_drivers.scpi_dispatcher import bind_var

class TAISDashboard(ctk.CTk):
    # %% TAISDashboard INIT    

    def __init__(self):
        super().__init__()     
              
        # Track connection state + UI mode
        self.connected = False
        self.mode = "disconnected" #mode: "disconnected", "connected", "analysis"
        # -- brighter color attriute and method --
        self.base_colors = ctk.ThemeManager.theme["CTkButton"]["fg_color"]
        self.pop_colour = adjust_brightness

        # --- Main container ---
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True)

        # Top Navigation Bar
        self.navbar = ctk.CTkFrame(self.main_frame, height=40)
        self.navbar.pack(fill="x", side="top")
        
        # Initialization of attribute to make it available in TAIS panel
        self.stage_limits = {'x': 14, 'z': 14}

        # Panel buttons (disabled until connected)
        self.panel_buttons = {}
        for name in ["Tais", "Oscilloscope", "Stage", "Shutters"]:
            btn = ctk.CTkButton(
                self.navbar,
                text=name,
                fg_color="gray",
                state="disabled", # disabled until instruments are connected
                command=lambda b=name: self.show_panel(b)
            )
            btn.pack(side="left", padx=5, pady=5)
            self.panel_buttons[name] = btn

        # Analysis always available at home panel (connected panel)
        btn = ctk.CTkButton(
            self.navbar,
            text="Analysis",
            state="normal",
            command=lambda b="Analysis": self.show_panel(b)
        )
        btn.pack(side="left", padx=5, pady=5)
        self.panel_buttons["Analysis"] = btn

        # # --- Home Dashboard = Panel container frame (default view) --- 
        self.panel_container = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.panel_container.pack(fill="both", expand=True)

        # Theme toggle for dark/light mode 
        self.mode_switch = ctk.CTkSwitch(
            self.navbar,
            text="Dark Mode",
            command=self.toggle_theme
        )
        self.mode_switch.pack(side="right", padx=15)
        self.mode_switch.select() # Set default state to ON (pressed)

        # Connect button  (Connect/Disconnect/Exit button)
        self.connect_button = ctk.CTkButton(
            self.navbar,
            text="Connect Instruments",
            command=self.toggle_connection,
            fg_color="green",
            hover_color="darkgreen"
        )
        self.connect_button.pack(side="right", padx=50)



        # --- Persistently track the COM entry layout directly on navbar ---
        self.com_frame = ctk.CTkFrame(self.navbar, fg_color="transparent")
        
        # Fixed functional stage helper
        def validate_com_input(text):
            if text == "" or text.isdigit():
                return True
            return False

        # COM Port widget - label
        ctk.CTkLabel(
            self.com_frame,
            text="COM Port:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, padx=(0, 10), pady=5)

        vcmd = (self.register(validate_com_input), "%P")

        # COM Port widget - numeric input
        self.com_port_entry = ctk.CTkEntry(
            self.com_frame, 
            textvariable=None, # Assigned dynamically below during variable validation
            width=40,
            validate="key",
            validatecommand=vcmd,

            fg_color=("#EAEAEA", "#2D2D2D"),         # Blends seamlessly with current active theme background
            text_color=("#202020", "#E0E0E0"),       # High contrast legible text colors
            border_color=("#CCCCCC", "#404040"),     # Muted border outline transitions
            corner_radius=6,                         # Softens the input look to match your navbar tabs
            border_width=1                           # Kept thin and clean
        )

        self.com_port_entry.grid(row=0, column=1, pady=5)

        # Branding Home Dashboard (default disconnected view)
        logo_name = "logoTAIS.png"
        import sys 
        if getattr(sys, "frozen", False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
        
        logo_path = os.path.join(base_dir, "assets", logo_name)

        try:
            self.logo_image = ctk.CTkImage(
                light_image=Image.open(logo_path),
                dark_image=Image.open(logo_path),
                size=(400, 400)
            )
            self.footer_logo_image = ctk.CTkImage(
                light_image=Image.open(logo_path),
                dark_image=Image.open(logo_path),
                size=(40, 40)
            )
        except FileNotFoundError:
            self.logo_image = None
            self.footer_logo_image = None
            print(f"Warning: {logo_name} not found")

        # Show branding at startup
        add_branding(self)
        
        # --- Attributes initialization before panels building ---
        self.init_scope_vars()
        self.init_shutters_vars()
        self.init_metadata_vars()
        self.init_tais_vars()
        self.init_analysis_vars()
        self.init_stage_vars()

        try:
            load_last_setup(self)
            # print("DEBUG: Startup profile loaded successfully.")
        except Exception as e:
            print(f"Warning: Could not read history setup on startup ({e}). Fallback defaults applied.")


        # Initialize scope_settings dict BEFORE binding
        self.scope_settings = {k: v.get() for k, v in self.scope_vars.items()}
        # Bind all variables
        for key in self.scope_vars:
            bind_var(self, key)


        # Hardcoded USB port for stage conenction
        # self.com_port = 3 # 4 for PicoQ PC, 3 for my Lenovo PC and MSI PC
        self.com_port = int(self.stage_vars['com_port'].get() or 3) # 4 for PicoQ PC, 3 for my Lenovo PC and MSI PC
        # added a fallback 3 in case lastsetup is empty

        #reset the dictioary witht the fallback
        self.stage_vars["com_port"].set(self.com_port)

        # Links to the input default value regardless of fallback
        self.com_port_entry.configure(textvariable=self.stage_vars["com_port"])

        # Initialize update-box for all panels
        self.status_box = {}
        # Initialize right side variables of the panel for all panels
        self.run_button = {}
        self.right_panel = {}
        self.plot_frame = {}

        # --- Create all panels (once and for all) ---
        self.panels = {
            "Tais": TAISAcquisitionPanel(self.panel_container, self),
            "Oscilloscope": OscilloscopePanel(self.panel_container, self),
            "Stage": StagePanel(self.panel_container, self),
            "Shutters": ShuttersPanel(self.panel_container, self),
            "Analysis": AnalysisPanel(self.panel_container, self),
        }

        # Hide all panels initially
        for p in self.panels.values():
            p.pack_forget()

        # Show Home Dashboard (disconnected panel)
        self.show_disconnected_panel()


    #%% TAISDashboard METHODS
    # %% Gui variables init methods

    def init_stage_vars(self):
        """
        Initialize all STAGE-related variables.
        """
        self.stage_vars = {
            "speed": ctk.StringVar(value="50000"), 
            'x': ctk.StringVar(value="0.00"),
            'z': ctk.StringVar(value="13.00"),
            "com_port": ctk.IntVar()
            }


    def init_analysis_vars(self):
        """
        Initialize ALL ANALYSIS-related Tk variables.
        This must contain every input used in the TAIS panel.
        """
    
        self.analysis_vars = {               
            #Checkbox baseline
            'subtract_baseline': ctk.BooleanVar(),
            #Smoothing process
            'smoothing': ctk.BooleanVar(),
            'subsample_factor': ctk.StringVar(),
            
            # Sata gatherd for fit, starting at time x0
            'x0': ctk.StringVar(),
            #Initial fixtvariables guesses
            'guess_ampl': ctk.StringVar(),
            'guess_tau': ctk.StringVar(),
            'guess_x0': ctk.StringVar(),
            'guess_y0': ctk.StringVar(),
            
            # Global fit checkbox
            'global_tau': ctk.BooleanVar(),
            
            # Parameters bounds
            'enable_bounds': ctk.BooleanVar(),
            'ampl_min': ctk.StringVar(),
            'ampl_max': ctk.StringVar(),
            'tau_min': ctk.StringVar(),
            'tau_max': ctk.StringVar(),
            
            # Show fit checkbox
            'show_fit': ctk.BooleanVar(),
            
            # Img Cutoff limits
            "ampl_lower_limit": ctk.StringVar(),
            "ampl_upper_limit": ctk.StringVar(),

        }
                
    
    def init_tais_vars(self):
        """
        Initialize ALL TAIS-related Tk variables.
        This must contain every input used in the TAIS panel.
        """
        self.tais_vars = {
            # Stage positions (numeric)
            "x1": ctk.DoubleVar(),
            "x2": ctk.DoubleVar(),
            "x_step": ctk.DoubleVar(),
            "z1": ctk.DoubleVar(),
            "z2": ctk.DoubleVar(),
            "z_step": ctk.DoubleVar(),
            
            # Save flag
            "save_data": ctk.BooleanVar(value=False),
            "save_folder": ctk.StringVar(),
            "save_raw_plot": ctk.BooleanVar(value=False),
        }
    
    
    def init_metadata_vars(self):
        """
        Initialize ALL metadata-related Tk variables.
        This must contain every input used in the TAIS panel.
        """
        self.metadata_vars = {
            # Metadata (strings)
            "sample": ctk.StringVar(),
            "solvent": ctk.StringVar(),
            "gas": ctk.StringVar(),
            "temperature": ctk.StringVar(),
    
            "absorbance_at_pump_wl": ctk.StringVar(),
            "pump_wavelength_nm": ctk.StringVar(),
            "probe_wavelength_nm": ctk.StringVar(),
    
            # Comments
            "comments": ctk.StringVar(),
        }
    
    def init_shutters_vars(self):
        self.shutters_vars = {
            "Probe": ctk.BooleanVar(value=False),
            "Pump": ctk.BooleanVar(value=False),
        }

    def init_scope_vars(self):
        #this must contain all the inputs in the panel otherwise it breaks!
        self.scope_vars = {        
            # Display Status
            "display": ctk.StringVar(),
            # Signal Channel
            "signal_channel": ctk.StringVar(),
            "signal_enabled": ctk.BooleanVar(),
            "vertical_position_div": ctk.DoubleVar(),
            "coupling": ctk.StringVar(),
            "acq_mode": ctk.StringVar(),
            # Trigger
            "trigger_channel": ctk.StringVar(),
            "trigger_enabled": ctk.BooleanVar(),
            "trigger_level_mv": ctk.DoubleVar(),
            "trigger_type": ctk.StringVar(),
            "trigger_event_mode": ctk.StringVar(), 
            "trigger_mode": ctk.StringVar(), 
            "trigger_edge": ctk.StringVar(),
            "tgr_vertical_scale_mv": ctk.DoubleVar(),
            "tgr_offset_mv": ctk.DoubleVar(),
            "tgr_vertical_position_div": ctk.DoubleVar(),
            "tgr_bandwidth_mhz":ctk.StringVar(),
            "tgr_coupling":ctk.StringVar(),
            
            # Laser repetition rate
            "repetition_value": ctk.StringVar(),
            "repetition_unit": ctk.StringVar(),
            # Bandwidth
            "bandwidth_mhz": ctk.StringVar(),
            #HD Acquisition
            "hd_resolution": ctk.BooleanVar(),
            # Acquisition mode
            "fast_segmentation": ctk.BooleanVar(),
            # Averages
            "number_of_averages": ctk.StringVar(),
            # Vertical scale
            "vertical_scale_mv": ctk.DoubleVar(),
            # Timebase
            "time_value": ctk.DoubleVar(),
            "time_unit": ctk.StringVar(),
            # Offset
            "offset_mv": ctk.DoubleVar(),
            "auto_offset": ctk.BooleanVar(),
            "auto_offset_pump": ctk.BooleanVar(),

            "num_cycles": ctk.StringVar(),
            "segments_per_cycle": ctk.StringVar(),

            "RLmode":  ctk.StringVar(),
            "record_length_max": ctk.IntVar(value=int(10e3)),  # used when AUTO
            "record_length_manual": ctk.IntVar(),   # used when MANUAL
            
            "SRmode":  ctk.StringVar(),
            "sample_rate_min": ctk.IntVar(value=int(10e6)), # used when AUTO
            "sample_rate_manual": ctk.IntVar(),    # used when MANUAL
            
            "horizontal_position_s": ctk.DoubleVar(value=0.0),
            "reference_point_pct": ctk.DoubleVar(value=10),
            
            "shutters": ctk.StringVar(value="both"),
        }

    #%% Show Panel Method
    def show_panel(self, name):        
        # Clear dashboard of brandings and footers
        clear_branding(self)   # remove home big branding
        clear_footer(self)     # remove old little footer (if any)
        
        # Hide the COM port layout explicitly when viewing sub-panels
        self.com_frame.pack_forget()
    
        # hide all panels
        for p in self.panels.values():
            p.pack_forget()

        # show selected panel
        self.panels[name].pack(fill="both", expand=True)
    
        # add footer at current panel 
        add_footer(self)
    
        #Update NavBar
        for btn_name, btn in self.panel_buttons.items():
            # Highlight active NavBar panel button
            if btn_name == name:
                btn.configure(
                    fg_color=  ctk.ThemeManager.theme["CTkButton"]["fg_color"],
                    hover_color = ctk.ThemeManager.theme["CTkButton"]["hover_color"]
                )
            else:
                # Downlight non-active NavBar panel buttons
                btn.configure(fg_color="gray", hover_color="darkgray")

        # Exceptional case of Analysis panel: reporpose connect button
        if name == "Analysis":
            # Actual recovery of values, needed here for analysis panel
            load_last_setup(self) 
            
            self.mode = "analysis"
            self.connect_button.configure(
                text="Exit",
                fg_color="red",
                hover_color="darkred",
                command=self.exit_analysis
            )
        else:
            self.mode = "connected"

    
    #%% Connection Logic 
    
    def toggle_connection(self):
        # Toggle of the pop-up connection window
        if not self.connected:
            self.ask_connection_confirmation()
        else:
            if self.disconnect_instruments():
                self.connected = False
                self.mode = "disconnected"
                self.show_disconnected_panel()

    def ask_connection_confirmation(self):
        popup = ctk.CTkToplevel(self)
        popup.title("Confirm Connection")
        # Desired  pop-up window size
        width, height = 380, 200
        # Get screen dimensions
        screen_w = popup.winfo_screenwidth()
        screen_h = popup.winfo_screenheight()
        # Compute position to center the window
        x = int((screen_w / 2) - (width / 2))
        y = int((screen_h / 2) - (height / 2))
        # Apply centered geometry
        popup.geometry(f"{width}x{height}+{x}+{y}")
        popup.grab_set()
        
        # Texts and buttons inside pop-up window
        ctk.CTkLabel(
            popup,
            text="Proceed with instruments connection?",
            font=ctk.CTkFont(size=20)
        ).pack(pady=20)

        ctk.CTkLabel(
            popup,
            text="⚠️WARNING:",
            font=ctk.CTkFont(size=14),
            text_color="orange"
        ).pack()

        ctk.CTkLabel(
            popup,
            text="Stage will move for calibration.",
            font=ctk.CTkFont(size=14)
        ).pack(pady=10)

        btn_frame = ctk.CTkFrame(popup, fg_color="transparent")
        btn_frame.pack(pady=10)

        def proceed():
            popup.destroy()
            self.show_loading_popup()

        def cancel():
            popup.destroy()
            self.connected = False
            self.mode = "disconnected"
            self.show_disconnected_panel()
        

        # Connect button
        ctk.CTkButton(
            btn_frame, text="Connect",
            fg_color="green",
            hover_color="darkgreen",
            command=proceed
        ).pack(side="left", padx=25)

        # Cancel button
        ctk.CTkButton(
            btn_frame, text="Cancel",
            fg_color="red",
            hover_color="darkred",
            command=cancel
        ).pack(side="right", padx=25)
        

    #%% Connect/Disconnect Intruments Method
    
    def connect_instruments(self):
        # Initialize plot attribute to refresh everytime i connect
        self.plots = []
        self.current_plot = 0

        # Grab whatever is currently inside the navbar text field (user-defined or last setup)
        try:
            user_selected_com = self.stage_vars["com_port"].get()
            # An IntVar defaults to 0 if empty or uninitialized in some states
            if user_selected_com == 0: # Zero is not a COM value
                user_selected_com = None
        except Exception:
            user_selected_com = None

        def com_port_update():
            # If the entry field isn't clear or zero, make sure backend engine tracking matches
            if user_selected_com: # excludes Nnne and zero
                self.com_port = int(user_selected_com)
                save_last_setup(self)
                print('Connecting via COM port:', self.com_port)
            else:
                print('Connecting via last seutp COM port:', self.com_port)

            # Updates the text in stage panel in both cases
            self.com_port_display_var.set(f"Stage Connected\nto COM{self.com_port}") #this loine update the text in the stage panel without the need of rebuilding it

            #Little break to see the message below
            time.sleep(0.5)

        return [
            ("Connecting oscilloscope...", lambda: connect_and_initialize(self)),
            ("Verifying COM port configuration...", com_port_update),
            ("Recovering last setup...", lambda: load_last_setup(self)),
            ("Stage calibration...", lambda: initialize_stage(self)),
            ("Initializing shutters...", lambda: setattr(self, "laser_relays", initialize_shutters())),
            ("Finalizing...", lambda: time.sleep(0.15)),
        ]


    def disconnect_instruments(self):
        # refresh panels and disconnects
        for p in self.panels.values():
            if not p == "Analysis":
                p.rebuild()
            
        print("Disconnecting instruments...")
        
        # Save shutdown
        print('\nShutters Closed.')
        shutter(self,'pump', 'off')
        shutter(self,'probe', 'off')
        
        self.RSscope.disconnect() 
        
        self.StageController.close() 
        print('\nStage disconnected.')

        return True

    #%% UI STATE
    def show_connected_panel(self):
        # Ensure COM layout is hidden safely on active system connections
        self.com_frame.pack_forget()

        # Default panel after conenction is the Tais Acquisition Panel
        self.show_panel("Tais")

        # Enable navigation panel buttons except the analysis one
        for name, btn in self.panel_buttons.items():
            if name == "Analysis":                
                btn.configure(state="disabled") 
            else:
                btn.configure(state="normal")

        # Reporpose the connect button to the disconnect one
        self.connect_button.configure(
            text="Disconnect Instruments",
            fg_color="red",
            hover_color="darkred",
            command=self.toggle_connection
        )
        
        
    def show_disconnected_panel(self):
        clear_branding(self)   
        
        # hide all panels
        for p in self.panels.values():
            p.pack_forget()
    
        clear_footer(self)     
        add_branding(self)     

        # Expose the COM port input frame on navbar strictly inside the disconnected view state
        self.com_frame.pack(side="right", pady=5, padx=15)

        # Reset Connect Instruments button back 
        self.connect_button.configure(
            text="Connect Instruments",
            fg_color="green",
            hover_color="darkgreen",
            command=self.toggle_connection
        )

        # Disable instrument‑dependent panels, enable Analysis panel
        for name, btn in self.panel_buttons.items():
            if name == "Analysis":
                btn.configure(
                    state="normal",
                    fg_color = ctk.ThemeManager.theme["CTkButton"]["fg_color"],
                    hover_color =  ctk.ThemeManager.theme["CTkButton"]["hover_color"],
                    command=lambda b="Analysis": self.show_panel(b)
                )
            else:
                btn.configure(state="disabled", fg_color="gray", hover_color="darkgray")

    def exit_analysis(self):
        unfreeze_panel(self.panel_container)
        self.show_disconnected_panel()

    def toggle_theme(self):
        if self.mode_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    #%% LOADING POPUP 
    
    def show_loading_popup(self):
        # Create toplevel modal window for connection status
        popup = ctk.CTkToplevel(self)
        popup.title("Connecting Instruments")

        # Center the pop-up window on the user's screen
        width, height = 420, 140
        screen_w = popup.winfo_screenwidth()
        screen_h = popup.winfo_screenheight()
        x = int((screen_w / 2) - (width / 2))
        y = int((screen_h / 2) - (height / 2))
        popup.geometry(f"{width}x{height}+{x}+{y}")
        popup.grab_set()

        # Initialize progress text label and progress bar
        label = ctk.CTkLabel(popup, text="Starting connection...")
        label.pack(pady=10)
    
        progress = ctk.CTkProgressBar(popup, width=350)
        progress.pack(pady=10)
        progress.set(0)

        # Helper callback to safely update UI elements from background thread
        def update(step, text):
            popup.after(0, lambda: (
                progress.set(step),
                label.configure(text=text)
            ))

        # Helper callback to handle final popup state and application mode update
        def finish(success):
            def _finish():
                if success:
                    # Update status and transition application to connected view
                    label.configure(text="Connection complete!")
                    self.connected = True
                    self.mode = "connected"
                    self.show_connected_panel()
                    
                    # Automatically close only on success
                    popup.after(800, popup.destroy)
                else:
                    # Display failure message and keep UI state disconnected
                    label.configure(text="Connection failed. \nCheck instruments connection \nand enter the correct COM port for stage.",        
                                    text_color="orange")
                    self.connected = False
                    self.mode = "disconnected"
                    self.show_disconnected_panel()
                    
                    # Create the OK button to let the user close it manually
                    ok_button = ctk.CTkButton(
                        popup, 
                        text="OK", 
                        command=popup.destroy
                    )
                    ok_button.pack(pady=10) # Adjust packing/placing to match your layout

            popup.after(0, _finish)

        # Worker thread logic to safely handle blocking hardware connection calls
        def worker():
            # Visual progress bar between execution phases
            def animate_step(start, end, duration=0.1):
                steps = 20  
                for i in range(steps):
                    t = start + (end - start) * (i / steps)
                    update(t, current_text)
                    time.sleep(duration / steps)
    
            try:
                # Fetch connection sequence and run each step sequentially
                steps = self.connect_instruments()
                total = len(steps)
    
                for i, (text, func) in enumerate(steps):
                    start = i / total
                    end   = (i + 1) / total
    
                    current_text = text
                    update(start, text)
                    func()
                    animate_step(start, end)
    
                finish(True)
    
            except Exception as e:
                print("Connection error:", e)
                finish(False)

        # Launch non-blocking worker thread for connection process
        threading.Thread(target=worker, daemon=True).start()
