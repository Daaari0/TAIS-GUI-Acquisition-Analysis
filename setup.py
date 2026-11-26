# -*- coding: utf-8 -*-
"""
Created on Sat Dec  6 19:43:58 2025

@author: Dario
"""
# .\setup.py


from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but you can fine-tune:
build_exe_options = {
    "packages": ["os", "time", "queue", "customtkinter", "glob", "pandas",
                 "numpy", "PIL", "matplotlib", "tkinter",
                 "scipy", "time", "seaborn", "ast", "colorsys",
                 "pyhid_usb_relay", 'pyusb', "threading", "pyvisa",
                 "json"],  # add your required packages
    "include_files": ["assets\logoTAIS.png"],   # include non-Python files
}

setup(
    name="TAIS",
    version="1.0",
    description="TAIS GUI Project",
    options={"build_exe": build_exe_options},
    executables=[Executable("main.py", base="Win32GUI", icon="assets\logoTAIS.ico")]
)