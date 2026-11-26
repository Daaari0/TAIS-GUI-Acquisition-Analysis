# -*- coding: utf-8 -*-
"""
Created on Sun Jan 11 16:37:28 2026

@author: dario
"""
#logic\oscilloscope_acquisition\acquisition_manager.py


# System, mathematics, and execution timing modules
import os, math, time
from datetime import datetime
from pathlib import Path

# Scientific data processing arrays
import numpy as np

# Core application management and layout mapping utilities
# from instruments_connection.RnS_scope_drivers.RnS_manager import  run_acquisition
from utils.functionality_manager import update_status
from utils.scpi_mapping import convert_input_to_SCPI

# Optical safety and beamline mechanical hardware controls
from instruments_connection.shutters import shutter

# Automated backup systems and background data caching pipelines
from logic.oscilloscope_acquisition.autosave import should_autosave, autosave_backup, get_daily_autosave_filename

def wait_until_previous_operation_done(scope):
    """ p1500 SCPI manual
    Query OPC status in the event status register
    If you activate a time-consuming operation and wait for completion with *OPC?, a time
    out could occur before the operation is finished and you do not receive the returned “1”. 
    In addition, the test program is blocked while waiting with *OPC?. It is not possible
    to process other (not interdependent) commands in the meantime or to communicate
    with other instruments. Thus, for time-consuming operations, you can avoid blocking the communication by
    sending the operation complete command *OPC:
    *CLS
    *OPC
    Afterwards you can poll the operation complete status in the event status register with
    *ESR?. This query returns the content of the event status register and afterwards clears the
    content. 

    *CLS    /   Clear status
    Sets the status byte (STB), the standard event register (ESR) and the EVENt part of
    the QUEStionable and the OPERation registers to zero. The command does not
    alter the mask and transition parts of the registers. It clears the output buffer.
    Usage:     Setting only

    *OPC   /    Operation complete
    Sets bit 0 in the event status register when all preceding commands have been execu
    ted. This bit can be used to initiate a service request. The query writes a "1" into the
    output buffer when all preceding commands have been executed, which is useful for
    command synchronization.

    The ESR is defined in IEEE 488.2. It can be compared with the EVENt part of a SCPI
    register. The event status register can be read out using command *ESR?.
    values: 0 is operation complete
            1 is not used
            2-5 different tupes of erros
            6 is user request
            7 turn on the intrument

            --info on p728  Manual
    """

    #scope.write("*CLS")  # set many flags zero #may hide unrelated errors, better not to use it this way
    scope.write("*OPC")  # arm completion flag
    # wait for acquisition to finish
    while True:
        # loop to check if the *OPC flag changed
        if int(scope.query("*ESR?")) & 1:
            break

def send_cmd(scope, cmd: str, wait:bool = False):
    '''unsed function, 
    # shouldit  be implement this function for all scope commands in the drivers?
    '''

    # Determine if it's a query or a write based on the question mark
    if cmd.strip().endswith('?'):
        response = scope.query(cmd)
    else:
        scope.write(cmd)
        response = None  # Write commands don't return instrument data

    # Your original wait structure kept exactly as requested
    if wait:
        wait_until_previous_operation_done(scope)
        
    return response



def wait_acquisition_completion(scope,
                                expected_waveforms,
                                laser_repetition_rate_hz,
                                stop_flag=None,
                                poll_interval=0.1,
                                buffer_ratio=2):  # buffer 2, so 3 times
    """
    Waits until the expected number of waveforms have been acquired.

    Parameters:
    - expected_waveforms: total number of waveforms to acquire
    - laser_repetition_rate_hz: laser pulse frequency in Hz
    - poll_interval: time between checks (seconds)
    - buffer_ratio: extra time buffer (default 200%, it waits until 3 times what should be necesary)
    - stop_flag: optional StopFlag() callable to interrupt acquisition

    Returns:
    - "DONE"     if acquisition completed
    - "STOPPED"  if user pressed STOP
    - "TIMEOUT"  if timeout occurred
    """

    expected_duration = expected_waveforms / laser_repetition_rate_hz
    timeout = expected_duration * (1 + buffer_ratio)

    start_time = time.time()
    while time.time() - start_time < timeout:

        # STOP-aware check
        if stop_flag and stop_flag():
            try:
                scope.control_acquisition("STOP")
            except Exception:
                pass
            return "STOPPED"

        try:
            current_count = scope.get_current_waveform_count()
            if current_count >= expected_waveforms:
                print('Acquisition succeded')
                return "DONE"
        except Exception:
            pass

        time.sleep(poll_interval)

    print('\nTimeout reached. Could not acquire waveforms')
    return "TIMEOUT"


def buffer_ratio_log(rep_rate_hz: float) -> float:
    """
    Buffer ratio with base=4 and scale=3.
    Final wait multiplier = (1 + buffer_ratio).

    Example values for base=4 and scale=3:

        rep rate      log10(rep)     buffer ratio     total multiplier
        --------      -----------     -------------    ----------------
         1 Hz            0               4.0                 5×
        10 Hz            1               7.0                 8×
       100 Hz            2              10.0                11×
        1 kHz            3              13.0                14×
       10 kHz            4              16.0                17×

    """
    base = 4.0      # minimum value
    scale = 3.0     # inscrese speed

    # clamp to avoid negative log10
    rep = max(rep_rate_hz, 1.0)

    buffer_ratio = base + scale * math.log10(rep)
    return buffer_ratio


def dynamic_wait_time(signals: int) -> float:
    """
    Customized waiting time
    considering the number of signals to average
    during segmentation acquisition.
    """
    if signals <= 100:
        wait = 1
    elif signals <= 1000:
        wait = 2
    elif signals <= 5000:
        wait = 8
    elif signals <= 10000:
        wait = 12.5
    else:
        wait = 13  # clampfor safety

    return max(wait, 1)

# %% RUN ACQUISITION - handles both type of average acquisition, even segments >10k

def run_acquisition(app, scope, stop_flag,
                    pump_status='ON',
                    probe_status='ON'):
    # Ensure the scope is set to STOP before running
    scope.control_acquisition(mode='STOP')
    # Ensure scope is ready
    time.sleep(0.1) #safe as it is inside the thread worker and short time duration

    if stop_flag():
        scope.control_acquisition(mode='STOP')
        return 'STOPPED'

    settings = convert_input_to_SCPI(app.scope_vars)

    VOLTS_per_DIV             = settings['vertical_scale_mv']/1000
    LASER_REPETITION_RATE_Hz  = int(settings['laser_repetition_rate_hz'])
    signal_channel            = settings['signal_channel']
    NUM_AVERAGE               = settings['number_of_averages']
    isSEGM_RUN                = (settings['fast_segmentation'][1] == 'ON')

    # Laser-rep-rate dependent buffer
    buffer_ratio = buffer_ratio_log(LASER_REPETITION_RATE_Hz)
    # Dynamic wait time to perform average in case of segmentation, considering avgs
    # wait_time_history_play = dynamic_wait_time(NUM_AVERAGE) #not in use anymore thanks to OPC loop

    #%% SEGMENTATION MODE
    if isSEGM_RUN:
        SEGMENTS = settings['fast_segmentation'][0]
        segments_per_cycle = 10000 if SEGMENTS == 'MAX' else SEGMENTS
        num_cycles = math.ceil(NUM_AVERAGE / segments_per_cycle)

        if num_cycles > 1:
            app.after(0, lambda:
                update_status(app, app.panel_in_use,
                              f"Segmentation ON → {segments_per_cycle} segments per cycle"))
            app.after(0, lambda:
                update_status(app, app.panel_in_use,
                              f"User requested {NUM_AVERAGE} averages → running {num_cycles} cycles",
                              delay_ms=10))

        running_avg = None
        acq_info = None

        # Creating the Autosave Folder, any PC bulletproof
        autosave_folder = Path.home() / ".RnS_scope_autosave"
        # on windows the folder will be created in C:\Users\<YOUR_USERNAME>\.RnS_scope_autosave
        autosave_folder.mkdir(exist_ok=True)  # checks if already exist, if so, nothing changed

        for cycle in range(num_cycles):

            if stop_flag():
                scope.control_acquisition(mode='STOP')
                return 'STOPPED'

            # Switching ON shutter(s) at every cycle, or user defined configuration
            # shutter(app, 'pump', pump_status)
            shutter(app, 'pump', settings['auto_offset_pump'])
            shutter(app, 'probe', probe_status)

            # Auto offset before each cycle, if user wants it (recomended)
            if settings['auto_offset']:
                scope.auto_vertical_offset(channel=signal_channel,
                                            target_scale=VOLTS_per_DIV,
                                            settle_time=0.2,
                                            verbose=False)


            if settings['auto_offset_pump'] == 'OFF':
                shutter(app, 'pump', pump_status) # not just ON, as in the penel the user decides
                time.sleep(0.5)


            if num_cycles > 1:
                app.after(0, lambda:
                    update_status(app, app.panel_in_use,
                                  f"--- Cycle {cycle+1}/{num_cycles} ---",
                                  delay_ms=10))

            scope.control_acquisition(mode='SINGLE')

            if stop_flag():
                scope.control_acquisition(mode='STOP')
                return 'STOPPED'

            wait_until_previous_operation_done(scope)

            scope.history_play() 

            if stop_flag():
                scope.control_acquisition(mode='STOP')
                return 'STOPPED'

            # Switching OFF both shutter(s) after acquisition, during history averaging
            shutter(app, 'pump', 'off')
            shutter(app, 'probe', 'off')


            # here was the hardcoded wait before
            wait_until_previous_operation_done(scope)  # this replace the hardcoded wait

            data, acq_info = scope.fetch_waveform(channel=signal_channel)
            wait_until_previous_operation_done(scope)

            data = np.array(data)

            if running_avg is None:
                running_avg = data.astype(float)
            else:
                running_avg += (data - running_avg) / (cycle + 1)



            # Safety feature: autosave before all cycles are acquried
            if should_autosave(cycle, num_cycles, num_cycles_treshold=2, min_cycle_gap=2):
                filename = get_daily_autosave_filename()
                XStart,  XStop, RecordLength, ValuesPerSample = acq_info
                time_array = np.linspace(XStart, XStop, int(RecordLength))

                autosave_backup(
                    time_array,
                    running_avg,
                    # just main parameters, not all of them
                    params={
                        "XStart": XStart,
                        "XStop": XStop,
                        "RecordLength": int(RecordLength),
                        "ValuesPerSample": ValuesPerSample,

                        "VOLTS_per_DIV": VOLTS_per_DIV,
                        "LASER_REPETITION_RATE_Hz": LASER_REPETITION_RATE_Hz,

                        "TOTAL AVERAGE COUNT": NUM_AVERAGE,
                        "cycle of 10'000 signals": cycle + 1,
                        "total cycles": num_cycles,
                        "timestamp": datetime.now().isoformat(),
                    },
                    directory=autosave_folder,
                    filename=filename,
                )





        app.after(0, lambda:
            update_status(app, app.panel_in_use,
                          "Done with all segmentation cycles.",
                          delay_ms=300))

        return running_avg, acq_info, (num_cycles, segments_per_cycle)

    #%%  NORMAL 'RUN' MODE
    else:
        # Switching ON both shutter(s) at the start of acquisition, or user defined configuration
        # shutter(app, 'pump', pump_status)
        shutter(app, 'pump', settings['auto_offset_pump'])
        shutter(app, 'probe', probe_status)

        if settings['auto_offset']:
            scope.auto_vertical_offset(channel=signal_channel,
                target_scale=VOLTS_per_DIV,
                settle_time=0.2,
                verbose=False)

        if settings['auto_offset_pump'] == 'OFF':
            shutter(app, 'pump', pump_status) # not just ON, as in the penel the user decides
            time.sleep(0.5)

        scope.control_acquisition(mode='RUN') #or SINGLE?

        try:
            if NUM_AVERAGE > 1:

                if stop_flag():
                    scope.control_acquisition(mode='STOP')
                    return 'STOPPED'



                status = wait_acquisition_completion(scope,
                                                expected_waveforms= NUM_AVERAGE,
                                                laser_repetition_rate_hz=LASER_REPETITION_RATE_Hz,
                                                stop_flag=stop_flag,             
                                                poll_interval=0.1,
                                                buffer_ratio=buffer_ratio)
                # print(f'status in run_Acq func {status}') #DONE, fine here

                if status == "STOPPED":
                    scope.control_acquisition("STOP")
                    return "STOPPED"
                
                elif status == "TIMEOUT":
                    app.after(0, lambda:
                        update_status(app, app.panel_in_use,
                                      "ERROR!\tCheck: \n\tOscilloscope History, Pump-Laser shutter "
                                      "\n\tTrigger settings, Trigger-Photodiode status",
                                      tag='error'))
                    scope.control_acquisition("STOP")
                    return "ERROR"
                
                # else: status == "DONE" # continues
                else:
                    # print('entered the else of the DONE flag')
                    data, acq_info = scope.fetch_waveform(channel=signal_channel)
                    wait_until_previous_operation_done(scope)
                    # print(f'inside the else of DONE flag, last line \n {(data,acq_info)}')

            else:
                print('\n single acquisition, no average')
                time.sleep(0.5) # should wait for one trigger only here
                data, acq_info = scope.fetch_waveform(channel=signal_channel)
                wait_until_previous_operation_done(scope)


        finally:
            # print('entered the finally of the runAve run_Acq func')
            # Shutter(s) OFF at the end, even if exceptions occur
            shutter(app, 'pump', 'off')
            shutter(app, 'probe', 'off')
            scope.control_acquisition(mode='STOP')

            # print(f'inside the finally, last line \n {(data,acq_info)}')

        return data, acq_info, ('', '')

#%% Pipeline-Logic for the threaded acquisition:


def execute_acquisition_sequence(app, stop_flag):

    # Early STOP, Check if STOP was pressed
    if stop_flag():
        return 'STOPPED'

    print('\nMeasuring...')

    # UI update must be scheduled on main thread
    app.after(0, lambda: update_status(app, "oscilloscope", "⏳ Measuring...", delay_ms=5))

    pump_status = 'ON' if app.shutters_vars["Pump"].get() else 'OFF'
    probe_status = 'ON' if app.shutters_vars["Probe"].get() else 'OFF'

    # Run acquisition
    result = run_acquisition(app,
                            app.RSscope,
                            stop_flag,
                            pump_status=pump_status,
                            probe_status=probe_status
                        )
    # print(f'result inside execute_acquisition_sequence\n {result}')

    # STOP pressed during acquisition
    if stop_flag():
        app.RSscope.control_acquisition(mode='STOP')
        return 'STOPPED'

    # Validate result
    if not (isinstance(result, tuple) and len(result) == 3):
        return 'STOPPED'

    # Unpack
    data, acq_info, segmentation_info = result

    # Update segmentation info (UI-safe because Tkinter variables are thread-safe for .set())
    num, seg = segmentation_info
    app.scope_vars["num_cycles"].set(str(num))
    app.scope_vars["segments_per_cycle"].set(str(seg))

    return data, acq_info

def gather_data_n_parameters(app, acq_info):  
    #Convert app.scope_vars in usable variables and SCIPI commands
    settings = convert_input_to_SCPI(app.scope_vars) 

    # Unpack acq. info
    XStart, XStop, RecordLength, ValuesPerSample = acq_info
    
    #Gathering all infos to one dictionary
    params = {
        
    # Time Parameters
    "XStart": XStart,
    "XStop": XStop,
    "RecordLength": int(RecordLength),
    "ValuesPerSample": ValuesPerSample,

    # Laser & acquisition mode
    "LASER_REPETITION_RATE_Hz": settings['laser_repetition_rate_hz'],
    "ACQ_MODE": settings['acq_mode'],
    "AVERAGE COUNT": settings['number_of_averages'],

    # Signal inputs
    "BANDWIDTH_MHz": settings["bandwidth_mhz"],
    "COUPLING": settings['coupling'],
    "VOLTS_per_DIV": settings['vertical_scale_mv'] / 1000,
    "TIME_DIV": settings['time_scale_s'],
    "OFFSET_VOLTS": settings['offset_mv'] / 1000,

    # Triggering
    "TRIGGER_LEVEL_VOLTS": settings['trigger_level_mv'] / 1000,

    # Segmentation & cycles
    "Segmentation ON": settings['fast_segmentation'],
    "num_cycles": settings['num_cycles'],
    "segments_per_cycle": settings['segments_per_cycle'],

    # SHutters status
    "shutters mode": app.scope_vars["shutters"].get(),

    # Metadata
    "sample": app.metadata_vars["sample"].get(),
    "solvent": app.metadata_vars["solvent"].get(),
    "gas": app.metadata_vars["gas"].get(),
    "temperature": app.metadata_vars["temperature"].get(),
    "absorbance_at_pump_wl": app.metadata_vars["absorbance_at_pump_wl"].get(),
    "pump_wavelength_nm": app.metadata_vars["pump_wavelength_nm"].get(),
    "probe_wavelength_nm": app.metadata_vars["probe_wavelength_nm"].get(),
    "comments": app.metadata_vars["comments"].get(),
}
    
    return params


def save_custom_csv(data, params, full_path):    
    #Folder and file nomenclature are managed via another indipendent btn

    # Write the CSV file
    with open(full_path, "w") as f:
        for key, value in params.items():
            f.write(f"{key} = {value}\n")
        f.write("\nSignal (V)\n")
        for value in data:
            f.write(f"{value}\n")

    return full_path  # Optional: return the filename used

def save_data_csv(data, params, x=None, save_time=False, path=""):

    if not path: #user didnt pass the path
        path = '.'
        date_str = datetime.now().strftime("%Y%m%d")

        counter = 0
        while True:
            filename = f'data_{date_str}_{counter:04d}.csv'
            full_path = path + filename
            #check if a file with this name already exists
            if not os.path.exists(full_path):
                break
            counter += 1
    else:
        full_path = path


    if save_time:
        if x is None:
            raise ValueError("x must be provided when save_time=True")
        if len(x) != len(data):
            raise ValueError("time and signal must have the same length")

    with open(full_path, "w") as f:
        for key, value in params.items():
            f.write(f"{key} = {value}\n")

        f.write("\n")

        if save_time:
            f.write("Time (s), Signal(V)\n")
            for xi, yi in zip(x, data):
                f.write(f"{xi}, {yi}\n")
        else:
            f.write("Signal (V)\n")
            for value in data:
                f.write(f"{value}\n")

    return full_path

def save_plot(app, fig, path):
    # Fullpath contains csv extension, change it
    root, _ = os.path.splitext(path)
    new_path = root + ".png"
    
    # Restore original size (in case GUI resized it)
    fig.set_size_inches(app.fig_orig_size)
    
    # Save with original DPI and size
    fig.savefig(new_path, dpi=fig.dpi, bbox_inches="tight")