# -*- coding: utf-8 -*-
"""
Independent fit analysis module

Created on Sat Nov 15 11:24:51 2025
@author: Dario
"""

#logic/analysis/fit_utils/Independent_fit.py

import queue, time

from logic.analysis.fit_utils.fit_utils import (
    preprocess_file,
    build_initial_guess_and_bounds,
    fit_exp_decay,
    
)


def independent_fit_main(app, fit_env_settings, params, stop_flag):
    """Perform independent exponential decay fits for each file."""
    path = fit_env_settings["path"]
    files = fit_env_settings["files"]
    baseline = fit_env_settings["y_baseline"] if fit_env_settings["YesBaseline"] else None
    x0_fit_start = fit_env_settings["x0_fit_start"]
    subsampled = fit_env_settings["IsSubsampled"]
    subsample_factor = int(fit_env_settings["subsample_factor"])
    x = fit_env_settings["x"]
    x_interval_fit = fit_env_settings["x_interval_fit"]
    number_of_points = fit_env_settings["number_of_points"]
    wants_to_plot = fit_env_settings["wants_to_plot"]

    apply_contrains = params['enable_bounds'] 
    print(f'\n\t apply_contrains = {apply_contrains}')


    Io_list, stage_positions_list, results = [], [], []
    
    # Early Stop
    if stop_flag():   return 'STOPPED'

    # Initial guesses and bounds (n_curves=1 for independent fit) 
    initial_guess, bounds = build_initial_guess_and_bounds(params, n_curves=1)
    

    print('\nStarting the FIT...')
    for file in files:
        # Early Stop
        if stop_flag():
            # Clear remaining plots from the queue so the interface stops rendering immediately
            if hasattr(app, "plot_queue"):
                try:
                    while True:
                        app.plot_queue.get_nowait()
                except queue.Empty:
                    pass
            return 'STOPPED'

        stage_pos, Io, abs_fit_values, x_fit_values = preprocess_file(path, file, baseline, 
                                                                      x, x0_fit_start, 
                                                                      subsample_factor,
                                                                      x_interval_fit, 
                                                                      number_of_points, 
                                                                      subsampled                                                                                )
        stage_positions_list.append(stage_pos)
        Io_list.append(Io)

        try:
            (A, x0, tau, y0), r_squared = fit_exp_decay(x_fit_values, abs_fit_values, initial_guess, bounds) 

        except RuntimeError as e:
            # Modified temporarily to print out the real underlying issue in your terminal
            print(f"Fit execution aborted for {file}. Details: {e}")
            A, x0, tau, y0, r_squared = None, None, None, None, None

        # Offload plotting datasets safely to the Main Thread UI queue instead of drawing directly
        if wants_to_plot and A is not None:
            if hasattr(app, "plot_queue"):
                payload = {
                    "x_fit": x_fit_values,
                    "abs_fit": abs_fit_values,
                    "file": file,
                    "fit_params": (A, x0, tau, y0),
                    "r_squared": r_squared
                }
                app.plot_queue.put(payload)
        elif A is None:
            print(f'\nError fitting {file}: A value not found')

        results.append((file, tau, A, x0, r_squared))

    print('\n\tDone.')
    print("File\t\tTau\t\tA\t\tx0\t\tR^2")
    for file, tau, A, x0, r_squared in results:
        if tau is not None:
            print(f"{file}\t{tau:.5f}\t{A:.5f}\t{x0:.5f}\t{r_squared:.3f}")
        else:
            print(f"{file}\tND")

    # Process the final waiting block with a safe queue-drain cancel
    if wants_to_plot and hasattr(app, "plot_queue"):
        while not app.plot_queue.empty():
            if stop_flag():
                # If stopped during final wait, wipe the queue completely so rendering halts mid-stream
                try:
                    while True:
                        app.plot_queue.get_nowait()
                except queue.Empty:
                    pass
                return 'STOPPED'
            time.sleep(0.05)  # Yield thread slice briefly to keep CPU usage low

    return stage_positions_list, Io_list, results