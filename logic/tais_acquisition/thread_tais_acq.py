# -*- coding: utf-8 -*-
"""
Created on Fri Jan  2 19:54:48 2026

@author: dario
"""
#logic\tais_acquisition\thread_tais_acq.py

# == Thread structure for TAIS acquisition ==

# System and threading utilities
import time, os, threading

# Hardware communication layers
from instruments_connection.shutters import shutter

# User interface state and thread management
from logic.thread_manager import run_thread, set_button_to_run, set_button_to_stop

# Data visualization utilities
from logic.plot_utils import plot_waveform

# Main application state and configuration storage
from utils.functionality_manager import freeze_panel, unfreeze_panel, update_status
from utils.last_setup_manager import save_last_setup
from utils.scpi_mapping import convert_input_to_SCPI
from utils.file_manager import filename_output

# Oscilloscope automation and data exporting pipelines
from logic.oscilloscope_acquisition.acquisition_manager import execute_acquisition_sequence
from logic.oscilloscope_acquisition.acquisition_manager import gather_data_n_parameters, save_data_csv# save_custom_csv
from logic.oscilloscope_acquisition.acquisition_manager import save_plot

# Experiment grid layout calculations
from logic.tais_acquisition.grid_calculation import stage_grid_size, decimal_range

# Experiment metadata entry dialogs
from panels.subpanels.tais_subpanels.save_tais_popup import open_metadata_popup


def restore_runTais_button(app):
    # Restore RUN button
    set_button_to_run(app,
                      panel="tais",
                      acq_logic=run_tais_acquisition,
                      btn_text="Run TAIS again")

def run_tais_acquisition(app):
    # This replace the one in tais panel

    # -----------------------------
    # FINISH LOGIC (main thread)
    # -----------------------------
    def tais_finish(app, status, result):
        print("Tais acquisition finished")
        # print(f'status = {status}')

        
        # Unfreeze panel
        unfreeze_panel(app.panel_container)

        # If acquisition completed normally → enable save button

        if status == "DONE":
            # Enable save button
            app.scope_save_button.configure(
                state="normal",
                fg_color="green",
                hover_color="darkgreen")

            print("\n\t✅ Finished.")
            update_status(app, "tais", "✅ Finished.", delay_ms=10)

        elif status == "STOPPED":
            # User pressed STOP
            app.RSscope.control_acquisition(mode='STOP')
            update_status(app, "tais", "Acquisition stopped.", delay_ms=10)
        else:  # ERROR
            update_status(app, "tais",
                          "ERROR!\tCheck: \n\tOscilloscope History, Pump-Laser shutter "
                          "\n\tTrigger settings, Trigger-Photodiode status",
                          tag='error')

        # Safe shutdown
        shutter(app, 'pump', 'off')
        shutter(app, 'probe', 'off')
        # Reset shutter vars
        app.shutters_vars["Pump"].set(False)
        app.shutters_vars["Probe"].set(False)

        # Restore RUN button
        restore_runTais_button(app)

    # -----------------------------
    # THREAD LOGIC (worker thread)
    # -----------------------------
    def tais_logic(app, stop_flag):
        print("Thread started")
        # Create a synchronized blocking event flag
        resume_event = threading.Event()

        # Popup to save option with metadata
        app.after(0, lambda: open_metadata_popup(app, app.panel_container, resume_event))
        print("Thread waiting for user input on the popup window...")

        # This forces this background thread to freeze right here until resume_event.set() runs
        resume_event.wait()
        print("User completed action. Resuming TAIS execution thread...")

        # Double check if stop was triggered while window was open
        if stop_flag():
            return "STOPPED"

        # == After popup for saving information ==

        # Retrieve Stage moving speed from its panel
        move_speed = int(app.stage_vars["speed"].get())
        
        # Convert app.scope_vars in usable variables
        settings = convert_input_to_SCPI(app.scope_vars)
        
        # Retrieve total points to make the progress bar work      
        total_points = app.total_points 
        
        print('\n🔁📡  Starting loop acquisition...\n')
        points_scanned = 0

        #TAIS LOOP STARTS HERE
        for j, z in enumerate(decimal_range(app.z_bounds[0], app.z_bounds[1], app.step_sizes[1])):
            if stop_flag():
                print("Stop requested inside acquisition")
                return "STOPPED"

            target_z = z

            if j > 0:
                # After first z value, to ensure bidirectional X scan it flips the order each time
                app.x_line = app.x_line[::-1]
        
            for x in app.x_line:
                
                if stop_flag():
                    print("Stop requested inside acquisition")
                    return "STOPPED"
                
                target_x = x

                # MOVING STAGE
                app.StageController.move_axes(target_x, target_z, move_speed)
                print('\n Moving Stage to position...')
                app.after(0, lambda: update_status(app, "tais", "Moving Stage to position...", delay_ms=5))

                if stop_flag():
                    print("Stop requested inside acquisition")
                    return "STOPPED"

                time.sleep(0.1)  # wait for stage stabilization 
            
                print('\n⏳ Measuring...')
                app.after(0, lambda: update_status(app, "tais", "⏳ Measuring...", delay_ms=5))

                # Run acquisition sequence
                result = execute_acquisition_sequence(app, stop_flag)

                if stop_flag():
                    print("Stop requested inside acquisition")
                    return "STOPPED"

                # Unpack result
                data, acq_info = result
                app.scope_results = (data, acq_info)
            
                print('\t Data acquired.')
                update_status(app, "tais", "Data acquired.", delay_ms=5)

                # Show acquired waveform
                plot_waveform(app, 'tais', data,
                              time_per_div=settings['time_scale_s'],
                              title=f'Average of {int(settings["number_of_averages"])} Waveforms')
                    
                points_scanned += 1
                print(f'\n\t** Scanned {points_scanned/total_points * 100:.1f} % ' +
                      'points so far **\n')
                app.after(0, lambda: update_status(app, "tais",
                              f"Scanned {points_scanned/total_points * 100:.1f} %  " +
                              "points so far",
                              delay_ms=5))
                

        
                # Saving Data
                if app.tais_vars["save_data"].get():
                    # Check next available formatted name in selected folder                                     
                    filename = filename_output(app, 
                                               prefix="TAIS", 
                                               folder= str(app.tais_vars["save_folder"].get()))

                    # Retrieve folderpath and filename
                    full_path = os.path.join(str(app.tais_vars["save_folder"].get()),
                                             filename)
                                        
                    # Retrieve all parameters and organize them in a dictionary
                    acq_parameters = gather_data_n_parameters(app, acq_info)
                    
                    # Add stage position 
                    acq_parameters.update({"Stage position (x,z)": (target_x, target_z)})

                    # Save data and info as csv 
                    # save_custom_csv(data, acq_parameters, full_path)
                    save_data_csv(data, acq_parameters, path=full_path)

                    
                    if app.tais_vars["save_raw_plot"].get():
                        save_plot(app, app.scope_fig, full_path)
                    
                    print('💾 Data saved.') 
                    
                    if app.tais_vars['save_raw_plot'].get():
                        save_plot(app, app.scope_fig, full_path)

                # Progress Bar update
                progress = points_scanned / total_points
        
                # Schedule GUI update safely
                app.after(0, lambda p=progress: app.tais_progressbar.set(p))
                
                if stop_flag():
                    print("Stop requested inside acquisition")
                    return "STOPPED"
        
        return "DONE"
    
    
    # ---------------------------------
    # BEFORE the thread task, this runs 
    # ---------------------------------

    app.panel_in_use = 'tais'

    print("Running the TAIS acquisition...")
    update_status(app, "tais", "Running acquisition...", delay_ms=10)

    # Save last setup
    save_last_setup(app)
    
    # Freeze everything except STOP button and progress bar
    freeze_panel(app.panel_container,
                 skip_widgets=[app.run_button["tais"],
                               app.tais_progressbar])

    # Extract values safely
    keys = ["x1", "x2", "x_step", "z1", "z2", "z_step"]
    values = {k: app.tais_vars[k].get() for k in keys}
    app.x_bounds = float(values["x1"]), float(values["x2"])
    app.z_bounds = float(values["z1"]), float(values["z2"])
    app.step_sizes = float(values["x_step"]), float(values["z_step"])

    x_count, z_count, app.total_points = stage_grid_size(app.x_bounds,
                                                         app.z_bounds,
                                                         app.step_sizes,
                                                         include_upper=True)
    
    # Generate list of x positions
    app.x_line = decimal_range(app.x_bounds[0], app.x_bounds[1], app.step_sizes[0])

    update_status(app, "tais", "Collected parameters", delay_ms=10)
    
    # Reset bar
    app.tais_progressbar.set(0)
    app.tais_progressbar.update()

    # Shutter mode
    mode = app.scope_vars["shutters"].get()

    app.shutters_vars["Pump"].set(False)
    app.shutters_vars["Probe"].set(False)

    # Open the appropriate shutters based on the selected experiment mode
    if mode == "Pump Hz":
        app.shutters_vars["Pump"].set(True)
    elif mode == "Probe CW":
        app.shutters_vars["Probe"].set(True)
    elif mode == "Both":
        app.shutters_vars["Pump"].set(True)
        app.shutters_vars["Probe"].set(True)
    elif mode== "Neither":
        # Keep both beam lines closed by default
        pass


    # -----------------------------
    # START THREAD (new manager)
    # -----------------------------
    stop_flag = run_thread(app,
                           task_logic=tais_logic,
                           finish_logic=tais_finish)

    # Store stop flag so STOP button can access it
    app.tais_stop_flag = stop_flag

    # Convert RUN button into STOP button (same pattern as oscilloscope)
    set_button_to_stop(app, panel="tais")