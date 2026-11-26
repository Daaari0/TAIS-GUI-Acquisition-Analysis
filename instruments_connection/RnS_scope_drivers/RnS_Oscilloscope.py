# -*- coding: utf-8 -*-
"""
Created on Mon Dec  8 13:50:28 2025

@author: Dario
"""

# instruments_connection\RnS_scope_drivers\RnS_oscilloscope_pkg\RnS_Oscilloscope.py

# Import connection
from .RnS_oscilloscope_pkg.config.connection import connect_oscilloscope, disconnect_oscilloscope

# Acquisition modules
from .RnS_oscilloscope_pkg.acquisition import acq_control, acq_settings

# Controls modules
from .RnS_oscilloscope_pkg.controls import display, trigger, horizontal_setup, vertical_setup

# Utility modules
from .RnS_oscilloscope_pkg.utils import visualization


class RnS_Oscilloscope:
    def __init__(self, resource_str: str, timeout_ms: int = 5000):
        """Initialize connection to the oscilloscope when object is created."""
        self.scope = self.connect(resource_str, timeout_ms)

    def connect(self, resource_str, timeout_ms):
        """Establish connection to the oscilloscope."""
        try:
            return connect_oscilloscope(resource_str, timeout_ms)
        except Exception as e:
            print(f"Connection failed: {e}")
            return None

    def disconnect(self):
        """Disconnect from the oscilloscope."""
        # Setting the display to ON
        self.set_remote_display(status='ON', verbose=False)
        # TODO: # works?
        disconnect_oscilloscope(self.scope)

    # == SCPI commands and query, Useful for troubleshuting ==
    def write(self, cmd: str):
        """Send a SCPI command to the oscilloscope."""
        if self.scope:
            return self.scope.write(cmd)
        else:
            raise RuntimeError("Scope not connected")

    def query(self, cmd: str):
        """Send a SCPI query and return the response."""
        if self.scope:
            return self.scope.query(cmd)
        else:
            raise RuntimeError("Scope not connected")

    def read(self):
        """Send a SCPI read and return the response."""
        if self.scope:
            return self.scope.read()
        else:
            raise RuntimeError("Scope not connected")

    # ---------------- Acquisition Control ----------------

    def control_acquisition(self, mode='SINGLE'):
        return acq_control.control_acquisition(self.scope, mode)

    def fetch_waveform(self, channel='CHAN1'):
        return acq_control.fetch_waveform(self.scope, channel)

    def get_current_waveform_count(self):
        return acq_control.get_current_waveform_count(self.scope)

    def wait_acquisition_completion(self, expected_waveforms, laser_repetition_rate_hz,
                                    poll_interval=0.1, buffer_ratio=2):

        return acq_control.wait_acquisition_completion(
            self.scope, expected_waveforms,
            laser_repetition_rate_hz,
            poll_interval,
            buffer_ratio)

    def show_history(self, state='OFF', TimePerAcq=4e-5):
        return acq_control.show_history(self.scope, state, TimePerAcq)

    def history_play(self):
        return acq_control.history_play(self.scope)

    def signals_available_in_history(self):
        return acq_control.signals_available_in_history(self.scope)

    def average_signals_count(self):
        return acq_control.average_signals_count(self.scope)

    # ---------------- Acquisition Settings ----------------
    def set_sample_rate(self, mode='AUTO', minimum_sr=5e+6, sample_rate=500e+6):
        return acq_settings.set_sample_rate(self.scope, mode, minimum_sr, sample_rate)

    def set_record_length(self, samples_per_waveform=10e+3, mode='AUTO', maximumRL=10e+3):
        return acq_settings.set_record_length(self.scope, samples_per_waveform, mode, maximumRL)

    def set_averaging_count(self, count):
        self.enable_segmented_memory(status='OFF')
        return acq_settings.set_averaging_count(self.scope, count)

    def set_acquisition_mode(self, mode='AVER'):
        return acq_settings.set_acquisition_mode(self.scope, mode)

    def set_HD_acquisition(self, bandwidth_Hz=10, status='OFF'):
        return acq_settings.set_HD_acquisition(self.scope, bandwidth_Hz, status)

    def enable_segmented_memory(self, segments='MAX', status='OFF'):
        return acq_settings.enable_segmented_memory(self.scope, segments, status)

    def driver_record_length(self, mode, value):
        """Wrapper to toggle between Automatic and Manual Record Length limits."""
        if mode == "AUTO":
            return self.set_record_length(mode="AUTO", maximumRL=value)
        else:
            return self.set_record_length(mode="MAN", samples_per_waveform=value)

    def driver_sample_rate(self, mode, value):
        """Wrapper to toggle between Automatic and Manual Sample Rate limits."""
        if mode == "AUTO":
            return self.set_sample_rate(mode="AUTO", minimum_sr=value)
        else:
            return self.set_sample_rate(mode="MAN", sample_rate=value)

    # ---------------- Display Controls ----------------
    def set_remote_display(self, status='OFF', verbose=True):
        return display.set_remote_display(self.scope, status, verbose)

    # ---------------- Trigger Controls ----------------
    def set_trigger_event_mode(self, mode="SING"):
        return trigger.set_trigger_event_mode(self.scope, mode)
    
    def set_trigger_type(self, trg_type="EDGE"):
        return trigger.set_trigger_type(self.scope, trg_type)
    
    def set_trigger_source(self, source="C3"):
        return trigger.set_trigger_source(self.scope, source)
    
    def set_trigger_edge(self, edge="NEG"):
        return trigger.set_trigger_edge(self.scope, edge)
    
    def set_trigger_level(self, level=-1.6e-3):
        return trigger.set_trigger_level(self.scope, level)
    
    def set_trigger_mode(self, mode="NORM"):
        return trigger.set_trigger_mode(self.scope, mode)
    
    #  FULL Trigger Control 
    def set_trigger(self, mode='NORM', level=-1.6e-3, event_mode='SING', trg_type='EDGE', source='C3', edge='NEG'):
        return trigger.set_trigger(self.scope, mode,  level, event_mode, trg_type, source, edge)

    # ---------------- Horizontal Setup ----------------
    def set_timescale(self, time_per_div):
        return horizontal_setup.set_timescale(self.scope, time_per_div)

    def set_timerange(self, timewindow):
        return horizontal_setup.set_timerange(self.scope, timewindow)

    def set_horizontal_position(self, channel='CHAN1', position_seconds=0.0):
        return horizontal_setup.set_horizaontal_position(self.scope, channel, position_seconds)

    def set_reference_point(self, channel='CHAN1', percentage=10):
        return horizontal_setup.set_reference_point(self.scope, channel, percentage)

    # ---------------- Vertical Setup ----------------
    def show_channel(self, channel='CHAN1', state='ON' , verbose=False):
        return vertical_setup.show_channel(self.scope, channel, state, verbose)

    def set_vertical_scale(self, channel='CHAN1', volts_per_div=0.05, verbose=False):
        return vertical_setup.set_vertical_scale(self.scope, channel, volts_per_div, verbose)

    def set_vertical_offset(self, channel='CHAN1', offset_volts=0.0):
        return vertical_setup.set_vertical_offset(self.scope, channel, offset_volts)

    def set_vertical_position(self, channel='CHAN1', position_divs=0.0):
        return vertical_setup.set_vertical_position(self.scope, channel, position_divs)

    def set_bandwidth(self, channel='CHAN1', bandwidth='FULL'):
        return vertical_setup.set_bandwidth(self.scope, channel, bandwidth)

    def set_coupling(self, channel='CHAN1', coupling='DC'):
        return vertical_setup.set_coupling(self.scope, channel, coupling)

    def autoscale_vertical(self, channel='CHAN1'):
        return vertical_setup.autoscale_vertical(self.scope, channel)

    def auto_vertical_offset(self, channel='CHAN1', target_scale=10e-3, settle_time=0.2, verbose=False):
        return vertical_setup.auto_vertical_offset(self.scope, channel, target_scale, settle_time, verbose)

    # ---------------- Visualization Utilities ----------------
    def plot_waveform_segmented(self, samples, time_per_div, num_divs=10, title='Oscilloscope Waveform'):
        return visualization.plot_waveform_segmented(samples, time_per_div, num_divs, title)

    def plot_waveform(self, samples, time_per_div, title='Oscilloscope Waveform'):
        return visualization.plot_waveform(samples, time_per_div, title)