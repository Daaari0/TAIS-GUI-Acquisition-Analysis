# -*- coding: utf-8 -*-
"""
Created on Tue Nov 25 15:05:11 2025

@author: Dario

- Folder and file selection
- Baseline file logic
"""

# utils\file_manager.py


import os, re
from tkinter import filedialog
from datetime import datetime


def select_folder(initial_dir=None):
    """Open a system folder dialog, formatting the output string paths cleanly."""
    folder = filedialog.askdirectory(initialdir=initial_dir)
    if not folder:
        return None, None

    # Standardize the path by ensuring it concludes with a trailing directory separator
    full_path = os.path.join(folder, '')
    folder_name = os.path.basename(folder.rstrip(os.sep))

    return full_path, folder_name


def select_data_folder(app):
    """UI action handler that extracts a directory path and maps it to the app panel state."""
    # Let the OS remember the last path by omitting a hardcoded root directory
    full_path, folder_name = select_folder()
    
    if full_path:
        app.analysis_vars["data_folder"].set(full_path)
        app.folder_label.configure(text=folder_name)
        print(f"\nSelected data folder: {folder_name}")
        
    return full_path, folder_name


def select_baseline_file(app):
    """Open a file dialog and update the app state."""
    file = filedialog.askopenfilename()
    if file:
        file_name = os.path.basename(file)
        app.baseline_label.configure(text=file_name)
        print("Selected baseline file:", file_name)

def filename_output(app, prefix="TAIS1pt", folder=None) -> str:
    """
    Scans the folder for existing CSV files matching the pattern and returns the next filename
        Next available filename in the format TAIS1px_YYYYMMDD_###.csv
    """
    # Determine which folder path to use
    if not folder:
        if app.output_folder!='':
                folder_path = app.output_folder
    else:
        folder_path = folder

    if folder_path:
        # Get today's date formatted as YYYYMMDD and create the regex pattern
        today = datetime.today().strftime("%Y%m%d")
        pattern = re.compile(rf"{re.escape(prefix)}_{today}_(\d{{3}})\.csv")

        # Scan folder files to find the highest existing index number
        max_index = -1
        for fname in os.listdir(folder_path):
            match = pattern.match(fname)
            if match:
                index = int(match.group(1))
                max_index = max(max_index, index)
        # Increment index and format the new output filename
        next_index = max_index + 1
        filename = f"{prefix}_{today}_{next_index:03d}.csv"
    # else:
    #     filename=''

    # Print and return the generated filename
    print(f'\nOutput filename: {filename}')
    return filename