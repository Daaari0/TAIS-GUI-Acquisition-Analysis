# -*- coding: utf-8 -*-
"""
Created on Sat Dec  6 19:43:58 2025

@author: Dario
"""
# .\setup.py
import sys
import os
from cx_Freeze import setup, Executable

# --- ENVIRONMENT DETECTOR PATCH ---
# Use sys.base_prefix instead of sys.executable. 
# This ensures that if you are inside a virtual environment (venv), 
# the script reaches out to the main system Python installation to grab critical core DLLs.
python_root = sys.base_prefix 

# Build absolute paths to the system's runtime files
python_dll = os.path.join(python_root, "python314.dll")
dlls_dir = os.path.join(python_root, "DLLs")

# Initialize the inclusion list with your static project assets
include_files = [
    (r"assets\logoTAIS.png", r"assets\logoTAIS.png") # Main logo image asset
]

# Force map the missing core python runtime DLL if it exists on your system prefix
if os.path.exists(python_dll):
    include_files.append((python_dll, "python314.dll"))
else:
    # Fallback: Manual hardcoded route to the global user path if the automated prefix scanner fails
    fallback_path = os.path.expandvars(r"%LOCALAPPDATA%\Programs\Python\Python314\python314.dll")
    if os.path.exists(fallback_path):
        include_files.append((fallback_path, "python314.dll"))

# Force copy low-level standard binary modules (e.g., _ssl, _socket, select extensions)
if os.path.exists(dlls_dir):
    include_files.append((dlls_dir, "lib/DLLs"))

# --- COMPILATION OPTIONS ---
build_exe_options = {
    # Explicitly list all libraries imported across your files to avoid hidden import crashes
    "packages": [
        "os", "sys", "time", "queue", "customtkinter", "glob", "pandas",
        "numpy", "PIL", "matplotlib", "tkinter", "scipy", "seaborn", 
        "ast", "colorsys", "pyhid_usb_relay", "threading", "pyvisa", "json"
    ],
    "include_files": include_files, # Inject the complete list of mapped files and DLLs
    "include_msvcr": True,          # Force includes Microsoft Visual C++ redistributable system runtimes
}

# --- MSI WINDOWS INSTALLER SYSTEM CONFIGURATION ---
bdist_msi_options = {
    "add_to_path": False,
    "initial_target_dir": "[ProgramFilesFolder]\\TAIS", # Installs directly into C:\Program Files\TAIS
}

# --- SHORTCUT TARGET DEFINITIONS ---
# To create multiple shortcuts (Start Menu AND Desktop), we pass a list of Executables targeting each folder.
executable_settings = [
    Executable(
        "main.py",
        base="gui",                         # Use "gui" instead of None to prevent the black terminal window from appearing
        icon=r"assets\logoTAIS.ico",        # Custom app logo icon
        target_name="TAIS.exe",
        shortcut_name="TAIS App",
        shortcut_dir="ProgramMenuFolder",   # Generates shortcut in the Windows Start Menu
    ),
    Executable(
        "main.py",
        base="gui",
        icon=r"assets\logoTAIS.ico",
        target_name="TAIS.exe",
        shortcut_name="TAIS App",
        shortcut_dir="DesktopFolder",       # Generates shortcut cleanly on the User Desktop
    )
]

# --- CORE CONTEXT SETUP CALL ---
setup(
    name="TAIS",
    version="1.0",
    description="TAIS GUI Project",
    options={
        "build_exe": build_exe_options,
        "bdist_msi": bdist_msi_options,
    },
    executables=executable_settings
)
