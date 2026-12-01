# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 14:07:24 2026

@author: dario
"""

#logic\oscilloscope_acquisition\thread_scope_acq.py


# Background execution tasks and interactive UI state transitions
from logic.thread_manager import run_thread, set_button_to_run, set_button_to_stop

# Live waveform rendering and plot generation modules
from logic.plot_utils import plot_waveform

# Main window lock states and command formatting maps
from utils.functionality_manager import freeze_panel, unfreeze_panel, update_status
from utils.scpi_mapping import convert_input_to_SCPI
from utils.last_setup_manager import save_last_setup

# Physical beamline safety hardware and hardware execution pipelines
from instruments_connection.shutters import shutter
from .acquisition_manager import execute_acquisition_sequence



def restore_run_button(app):
    set_button_to_run(
        app,
        panel="oscilloscope",
        acq_logic=run_scope_acquisition,
        btn_text="Run Acq. again"
    )


def run_scope_acquisition(app):

    # -----------------------------
    # FINISH LOGIC (main thread)
    # -----------------------------
    def oscilloscope_finish(app, status, result):
        print("Oscilloscope finished")
        print(f'status = {status}')

        unfreeze_panel(app.panel_container)

        if status == "DONE":
            # print('thread done flag')
            # Enable save button
            app.scope_save_button.configure(
                state="normal",
                fg_color="green",
                hover_color="darkgreen"
            )

            # Retrieve data
            data = app.scope_results[0]
            update_status(app, 'oscilloscope',
                          'Acquisition Done.\nPlotting waveform...',
                          delay_ms=100)

            # Convert settings
            settings = convert_input_to_SCPI(app.scope_vars)

            # Plot waveform
            plot_waveform(
                app,
                'oscilloscope',
                data,
                time_per_div=settings['time_scale_s'],
                title=f'Average of {int(settings["number_of_averages"])} Waveforms'
            )

            update_status(app, 'oscilloscope',
                          'Waveform displayed.', delay_ms=10)

        elif status == "STOPPED":
            # print('thread stop flag')
            # User pressed STOP
            app.RSscope.control_acquisition(mode='STOP')
            # Disable save button if thread was stopped
            app.scope_save_button.configure(state= 'disabled', fg_color="gray")

            update_status(app, 'oscilloscope',
                          'Acquisition stopped.', delay_ms=10)

        # else:  # ERROR
        elif status == "ERROR":
            # print('thread error flag')
            # Disable save button if an error occured
            app.scope_save_button.configure(state= 'disabled', fg_color="gray")
            update_status(app, 'oscilloscope',
                          'ERROR:\n\tTimeout reached: check trigger',
                          delay_ms=10, tag='error')

        # Shutdown shutters
        shutter(app, 'pump', 'off')
        shutter(app, 'probe', 'off')

        # Reset shutter vars
        app.shutters_vars["Pump"].set(False)
        app.shutters_vars["Probe"].set(False)

        # Restore RUN button
        restore_run_button(app)

    # -----------------------------
    # THREAD LOGIC (worker thread)
    # -----------------------------
    def oscilloscope_logic(app, stop_flag):
        print("Thread started")

        if stop_flag():
            return "STOPPED"

        # Run acquisition sequence
        result = execute_acquisition_sequence(app, stop_flag)
        # print(f'results from execute_acquisition_sequence\n {result}')

        if stop_flag():
            return "STOPPED"

        # Unpack result
        data, acq_info = result
        app.scope_results = (data, acq_info)

        return "DONE"

    # -----------------------------
    # BEFORE THREAD STARTS
    # -----------------------------
    app.panel_in_use = 'oscilloscope' #used in common scope-tais part of the code of  acquisition manager
    print("Running the scope acquisition...")

    #Double check it is disabled if scope doesnt enter finish logic
    app.scope_save_button.configure(state= 'disabled', fg_color="gray")
    
    from panels.oscilloscope_panel import collapse_settings_if_expanded
    collapse_settings_if_expanded(app)

    # Clear old plot
    if hasattr(app, "canvas_widget"):
        app.canvas_widget.get_tk_widget().destroy()

    update_status(app, "oscilloscope", "Running acquisition...", delay_ms=10)

    save_last_setup(app)

    # Freeze panel except STOP button
    freeze_panel(app.panel_container, skip_widgets=[app.run_button["oscilloscope"]])

    # Shutter mode
    mode = app.scope_vars["shutters"].get()

    app.shutters_vars["Pump"].set(False)
    app.shutters_vars["Probe"].set(False)

    if mode == "Pump Hz":
        app.shutters_vars["Pump"].set(True)
    elif mode == "Probe CW":
        app.shutters_vars["Probe"].set(True)
    elif mode == "Both":
        app.shutters_vars["Pump"].set(True)
        app.shutters_vars["Probe"].set(True)
    elif mode== "Neither":
        #leaves them both OFF
        pass


    # -----------------------------
    # START THREAD
    # -----------------------------

    stop_flag = run_thread(app,
                            task_logic=oscilloscope_logic,
                            finish_logic=oscilloscope_finish)


    # Store stop flag so STOP button can access it
    app.scope_stop_flag = stop_flag
    
    # Convert RUN button into STOP button
    set_button_to_stop(app, panel="oscilloscope")
    
