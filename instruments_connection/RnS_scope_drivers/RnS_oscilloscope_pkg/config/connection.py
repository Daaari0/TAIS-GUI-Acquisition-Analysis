# -*- coding: utf-8 -*-
"""
Created on Mon Jul 14 11:02:12 2025

@author: Dario
"""

# instruments_connection\RnS_scope_drivers\RnS_oscilloscope_pkg\config\connection.py

import pyvisa

def connect_oscilloscope(resource_str, timeout_ms=5000):
    # Initialize the VISA communication manager backend
    rm = pyvisa.ResourceManager()
    
    # Establish a connection to the instrument using its address string
    scope = rm.open_resource(resource_str)
    
    # Define the maximum time to wait for a hardware response before aborting
    scope.timeout = timeout_ms
    return scope


def disconnect_oscilloscope(scope):
    try:
        # Release the hardware connection and clear the communication port
        scope.close()
        print("Oscilloscope disconnected.")
    except Exception as e:
        # Catch and report any faults encountered while tearing down the connection
        print(f"Error disconnecting: {e}")