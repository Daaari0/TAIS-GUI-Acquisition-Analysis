# -*- coding: utf-8 -*-
"""
Created on Mon Dec  8 09:50:44 2025

@author: Dario
"""
# instruments_connection\stage.py

from .stage_drivers.StageController import StageFullController


def set_stage_limits(app, upper_x=13, upper_z=13):
    """Called after calibration to store axis limits."""
    app.stage_limits = {"x": upper_x, "z": upper_z}


def initialize_stage(app):
    com_port = app.com_port   # 4 for PicoQ #3 for my PC / customizable in homepage

    # Connects the stage
    app.StageController = StageFullController(com_port) 
    print('\n Stage initialized')
    
    # Calibrates the stage
    upper_x, upper_z = app.StageController.initialize() 
    print('\n Stage calibrated')
    
    # It sets the upper limits for both axes
    set_stage_limits(app, upper_x=upper_x, upper_z=upper_z)