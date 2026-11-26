# -*- coding: utf-8 -*-
"""
Created on Mon Dec  8 12:26:48 2025

@author: Dario
"""
# instruments_connection\shutters.py

import pyhid_usb_relay


def initialize_shutters():
    # Attempt to detect the physical USB relay board
    relay = pyhid_usb_relay.find()

    # Map lasers directly to relay IDs
    LASER_MAP = {'pump': 1, 'probe': 2}

    if relay is None:
        print("⚠️ No USB relay found")
        laser_relays = [None, LASER_MAP]
    else:
        print("✅ USB relay connected successfully.")
        laser_relays = [relay, LASER_MAP]

    return laser_relays


def shutter(app, laser, status='OFF',  verbose=False):
    """Turn a laser shutter ON or OFF."""
    # Unpack the hardware connection and mapping from the main application state
    relay, LASER_MAP = app.laser_relays

    # Fetch the channel ID; fail explicitly if an invalid laser name is requested
    shutter_id = LASER_MAP.get(laser.lower())
    if shutter_id is None:
        raise ValueError(f"Unknown laser: {laser}")

    # Evaluates 'status' to a boolean (True for ON, False for OFF) and flips the relay.
    relay.set_state(shutter_id, status.upper() == 'ON')

    if verbose:
        print(f'Set {laser.upper()} shutter (id={shutter_id}) to {status.upper()}')