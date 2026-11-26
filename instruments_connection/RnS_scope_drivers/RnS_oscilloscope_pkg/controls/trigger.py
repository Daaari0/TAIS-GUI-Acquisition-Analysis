# -*- coding: utf-8 -*-
"""
Created on Thu Jul 17 11:05:30 2025

@author: Dario
"""

# instruments_connection\RnS_scope_drivers\RnS_oscilloscope_pkg\controls\trigger.py


# %% TRIGGER

def set_trigger_event_mode(scope, mode="SING"):
    """
    Set the trigger event mode.
    Examples: SING (single), SEQ (sequence).
    """
    scope.write(f"TRIG:MEV:MODE {mode}")


def set_trigger_type(scope, trg_type="EDGE"):
    """
    Set the trigger type.
    Examples: EDGE, GLITch, WIDTh, RUNT, WINDow, etc.
    """
    scope.write(f"TRIG:EVEN:TYPE {trg_type}")


def set_trigger_source(scope, source="C3"):
    """
    Select the trigger source channel.
    Examples: C1, C2, C3, C4, EXTernanalog, LINE, D0–D15, SBUS1–4.
    """
    scope.write(f"TRIG:EVEN:SOUR {source}")


def set_trigger_edge(scope, edge="NEG"):
    """
    Set the trigger edge slope.
    Options: POS, NEG, EITH.
    """
    scope.write(f"TRIG:EVEN:EDGE:SLOP {edge}")


def set_trigger_level(scope, level=-1.6e-3):
    """
    Set the trigger level for event 1, channel 3.
    Level is in volts.
    """
    scope.write(f"TRIG:EVEN1:LEV3 {level}")


def set_trigger_mode(scope, mode="NORM"):
    """
    Set the trigger mode.
    Options: AUTO, NORM, FREerun.
    TRIGger:MODE <TriggerMode>
    
    AUTO
    The instrument triggers repeatedly after a time interval if the trig
    ger conditions are not fulfilled. If a real trigger occurs, it takes
    precedence. The time interval depends on the time base.
    NORMal
    The instrument acquires a waveform only if a trigger occurs.
    FREerun
    The instrument triggers after a very short time interval - faster
    than in AUTO mode. Real triggers are ignored.
    """
    scope.write(f"TRIG:MODE {mode}")


def set_trigger(scope, mode='NORM', level=-1.6e-3, event_mode="SING", trg_type="EDGE", source="C3", edge="NEG"):
    """
    Configure the oscilloscope trigger using modular helper functions.
    """
    set_trigger_event_mode(scope, event_mode)
    set_trigger_type(scope, trg_type)
    set_trigger_source(scope, source)
    set_trigger_edge(scope, edge)
    set_trigger_level(scope, level)
    set_trigger_mode(scope, mode)
    

    print("Oscilloscope Trigger settings:")
    print(f"\t Mode: {mode}")
    print(f"\t on a: {mode} event")
    print(f"\t Edge: {edge}")
    print(f"\t Source: {source}")

# %%AUTO SETTINGS - to be cheked


def auto_trigger(scope, channel='CHAN1'):
    """
    Automatically sets a trigger level based on signal amplitude.

    TRIGger:FINDlevel
     Sets the trigger level automatically to 0.5 * (MaxPeak – MinPeak).
     In a trigger sequence, "Find level" affects all active events of the sequence (A, B, and
     R event).
     Usage: 
    Event
     Asynchronous command
     Manual operation: See "Find level" on page 159
    """
    # Set temporary acquisition mode
    scope.write('ACQ:MODE NORM')
    scope.write('SING')  # Single-shot

    # Wait briefly for acquisition
    import time
    time.sleep(0.5)

    # Get waveform data
    scope.write('FORM ASC')
    scope.write(f'{channel}:DATA?')
    data = scope.read()
    samples = [float(x) for x in data.split(',') if x]

    if not samples:
        print("No data received for auto trigger.")
        return

    # Estimate trigger level
    min_val = min(samples)
    max_val = max(samples)
    trigger_level = (min_val + max_val) / 2

    # Set trigger
    scope.write('TRIG:MODE EDGE')
    scope.write(f'TRIG:EDGE:SOUR {channel}')
    scope.write(f'TRIG:LEV {trigger_level}')
    print(f"Auto trigger level set to {trigger_level:.3f} V")