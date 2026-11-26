# -*- coding: utf-8 -*-
"""
Created on Thu Jul 17 11:25:00 2025

@author: Dario
"""

from .acquisition.acq_settings import (
    set_acquisition_mode,
    set_record_length,
    set_sample_rate,
    enable_segmented_memory,
    set_averaging_count,
    set_HD_acquisition
)
from .acquisition.acq_control import (fetch_waveform,
                                      control_acquisition,
                                      get_current_waveform_count,
                                      wait_acquisition_completion,
                                      show_history,
                                      history_play)
from .config.connection import (connect_oscilloscope,
                                disconnect_oscilloscope)
from .controls.display import set_remote_display
from .controls.trigger import set_trigger
from .controls.horizontal_setup import (set_timescale,
                                        set_timerange,
                                        set_horizaontal_position,
                                        set_reference_point,
                                        )
from .controls.vertical_setup import (set_vertical_scale,
                                      set_vertical_offset,
                                      set_vertical_position,
                                      set_bandwidth,
                                      set_coupling,
                                      auto_vertical_offset)
from .utils.visualization import plot_waveform
