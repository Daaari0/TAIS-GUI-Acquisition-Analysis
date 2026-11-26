# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 14:54:02 2025

@author: dario
"""
# instruments_connection\oscilloscope.py

from .RnS_scope_drivers.RnS_Oscilloscope import RnS_Oscilloscope

def connect_and_initialize(app):
    # Connect
    app.RSscope = RnS_Oscilloscope(
        'USB0::0x0AAD::0x0197::1335.5050k04-200414::INSTR')