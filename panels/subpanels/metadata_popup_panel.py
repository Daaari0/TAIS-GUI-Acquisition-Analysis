# -*- coding: utf-8 -*-

# panels/subpanels/metadata_popup_panel.py


import os
import customtkinter as ctk
from panels.subpanels.metadata_inputs import add_metadata
from utils.file_manager import select_data_folder
from utils.file_manager import filename_output

class BaseMetadataPopup(ctk.CTkToplevel):
    """A generic, reusable metadata and file manager dialog popup."""
    
    def __init__(self, parent_frame, app, title, header_text, filename_prefix="DATA"):
        super().__init__(parent_frame)
        self.app = app
        self.parent_frame = parent_frame
        self.filename_prefix = filename_prefix
        
        # Window settings
        self.title(title)
        self.transient(parent_frame)
        self.grab_set()
        
        # Position sizing rules (Left half configuration)
        parent_frame.update_idletasks()
        screen_w = parent_frame.winfo_screenwidth()
        screen_h = parent_frame.winfo_screenheight()
        popup_w = int(screen_w * 0.45)
        popup_h = int(screen_h * 0.8)
        pos_x = 0
        pos_y = int((screen_h - popup_h) / 2)
        self.geometry(f"{popup_w}x{popup_h}+{pos_x}+{pos_y}")
        
        # UI Container layout
        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            self.container, text=header_text, font=ctk.CTkFont(size=20)
        ).pack(pady=20)
        
        # Embed common metadata fields
        self.metadata_frame = add_metadata(app, self.container)
        
        # Setup File Manager layout rows
        self.folder_row = 7
        self.setup_file_manager_widgets()
        
        # Action button container frame
        self.btn_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.btn_frame.pack(pady=20)

    def setup_file_manager_widgets(self):
        """Builds horizontal layout tracking destination directories and file updates."""
        print("\n--- DEBUG: [setup_file_manager_widgets] Starting ---")
        
        self.folder_frame = ctk.CTkFrame(self.metadata_frame)
        self.folder_frame.grid(row=self.folder_row, column=0, columnspan=2, sticky="w", padx=(20,0), pady=(0, 10))
        
        self.folder_frame.grid_columnconfigure(0, weight=1)
        self.folder_frame.grid_columnconfigure(1, weight=1)
        
        # Setup initial local display track from existing app variables
        initial_folder = getattr(self.app, "output_folder", "")
        print(f"DEBUG: Initial folder from app state: '{initial_folder}'")
        self.app.output_folder = initial_folder if initial_folder else ""
        
        # Generate an initial preview file string
        initial_filename = ""
        if self.app.output_folder:
            initial_filename = filename_output(self.app, prefix=self.filename_prefix, folder=self.app.output_folder)
        
        # Safely set or assign String Variable on the app object
        if not hasattr(self.app, 'filename_var'):
            self.app.filename_var = ctk.StringVar(value=initial_filename)
        else:
            self.app.filename_var.set(initial_filename)
        
        # Button layout
        ctk.CTkButton(
            self.folder_frame, 
            text="Select Folder",
            command=self._on_select_folder
        ).grid(row=0, column=0, sticky="w")
        
        # Clean the fallback display name for existing folder settings as well
        if self.app.output_folder:
            clean_initial = self.app.output_folder.rstrip(r'\/')
            display_name = os.path.basename(clean_initial) or self.app.output_folder
        else:
            display_name = "No folder selected"
            
        print(f"DEBUG: Initial display name calculation: '{display_name}'")
        
        self.folder_label = ctk.CTkLabel(
            self.folder_frame, 
            text=display_name,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.folder_label.grid(row=0, column=1, sticky="w", padx=10)

        # File path descriptor strings
        ctk.CTkLabel(self.metadata_frame, text="File will be saved as: ", state="disabled").grid(
            row=self.folder_row-1, column=1, sticky="e", padx=20, pady=(10, 0)
        )
        
        ctk.CTkEntry(self.metadata_frame, textvariable=self.app.filename_var, width=180, state="readonly").grid(
            row=self.folder_row, column=1, sticky="e", padx=20, pady=(0, 10)
        )
        print("--- DEBUG: [setup_file_manager_widgets] Completed ---\n")

    def _on_select_folder(self):
        """Intercepts operating system directory picking alerts and updates fields."""
        print("\n--- DEBUG: [_on_select_folder] Triggered ---")
        
        folder_result = select_data_folder(self.app)
        print(f"DEBUG: select_data_folder(self.app) returned raw object: {repr(folder_result)}")
        
        try:
            chosen_folder, _ = folder_result
            print(f"DEBUG: Unpacked successfully -> chosen_folder: '{chosen_folder}'")
        except Exception as e:
            print(f"DEBUG ERROR: Failed to unpack return value! Exception: {e}")
            return

        if chosen_folder:
            self.app.output_folder = chosen_folder
            
            # FIX: Strip trailing slashes so os.path.basename yields the folder name
            clean_path = chosen_folder.rstrip(r'\/')
            base_name = os.path.basename(clean_path)
            
            # Fallback if someone selects a root drive (e.g. C:\)
            if not base_name:
                base_name = chosen_folder
                
            print(f"DEBUG: Full path chosen: '{chosen_folder}'")
            print(f"DEBUG: Cleaned path processed: '{clean_path}'")
            print(f"DEBUG: Extracted basename: '{base_name}'")
            
            # Apply layout text modification
            self.folder_label.configure(text=base_name)
            print(f"DEBUG: Label configuration update attempted with text: '{base_name}'")

            # Update the folder label by gridding it again
            self.folder_label.grid(row=0, column=1, sticky="w", padx=10)
            # print(f"DEBUG: folder_label grid info: {self.folder_label.grid_info()}")

            # Auto-generate file naming preview structure
            new_filename = filename_output(self.app, prefix=self.filename_prefix, folder=chosen_folder)
            self.app.filename_var.set(new_filename)
            print(f"DEBUG: filename_var set to: '{new_filename}'")
        else:
            print("DEBUG: chosen_folder was evaluated as Empty/None. Logic skipped.")
            
        print("--- DEBUG: [_on_select_folder] Finished ---\n")