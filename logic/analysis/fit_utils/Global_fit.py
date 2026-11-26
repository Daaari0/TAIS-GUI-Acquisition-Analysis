# -*- coding: utf-8 -*-
"""
Global fit analysis module

Created on Sat Nov 15 11:13:34 2025
@author: Dario
"""
#logic\analysis\fit_utils\Global_fit.py

import time  
import queue 
import traceback  
import numpy as np
from scipy.optimize import curve_fit
                                                        
from logic.analysis.fit_utils.fit_utils import (
    preprocess_file,
    build_initial_guess_and_bounds,
    exp_decay,
    calc_r_squared,
)


def combined_model(x, *params, length_x_interval_fit, stop_flag=None):
    """Combined exponential decay model for multiple curves with an active thread-kill trap."""

    # Returning a string breaks SciPy's matrix math downstream. Raising an exception shatters it cleanly.
    if stop_flag is not None and stop_flag():   
        raise UserWarning("STOPPED")

    try:
        n_curves = (len(params) - 1) // 3
        x_fit = x[:length_x_interval_fit]
        tau = params[2 * n_curves]

        y = np.zeros_like(x)
        for i in range(n_curves):
            A = params[i]
            x0 = params[n_curves + i]
            y0 = params[2 * n_curves + 1 + i]

            segment = slice(i * len(x_fit), (i + 1) * len(x_fit))
            y[segment] = exp_decay(x[segment], A, x0, tau, y0)

        return y
    except Exception as e:
        if isinstance(e, UserWarning): raise e # Let our stop signal slip through untouched
        print(f"\n❌ ERROR inside combined_model: {e}")
        raise e


def fit_exponential_decay(x, y, p0, bounds, length_x_interval_fit, stop_flag):
    """Fit combined exponential decay model to data with stop check tracking."""
    
    # Wrap the model in a lambda to pass the stop_flag dynamically on every iteration
    wrapped_model = lambda x_data, *p_data: combined_model(
        x_data, *p_data, 
        length_x_interval_fit=length_x_interval_fit, 
        stop_flag=stop_flag
    )

    if stop_flag(): return "STOPPED"
        
    if bounds is not None:
        params, covariance = curve_fit(wrapped_model, x, y, p0, bounds=bounds)
    else:
        params, covariance = curve_fit(wrapped_model, x, y, p0)

    r_squared = calc_r_squared(x, y, wrapped_model, params)
    return params, r_squared



def global_fit_main(app, fit_env_settings, params, stop_flag):
    """Perform global fit analysis across multiple files with extensive debugging trace traps."""
    
    try:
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
        
        apply_contrains = params.get('enable_bounds', False)
        print(f'\n[DEBUG] Starting analysis pipeline for {len(files)} files.')
        print(f'[DEBUG] apply_contrains = {apply_contrains}')

        stage_positions, y_data_list, Io_list = [], [], []
        
        if stop_flag(): return "STOPPED"

        # Initial guesses and bounds
        initial_guess, bounds = build_initial_guess_and_bounds(params, n_curves=len(files))

        # Safely convert initial_guess values to floats.
        sanitized_p0 = []
        for val in initial_guess:
            try:
                sanitized_p0.append(float(val) if (val is not None and val != '') else 0.0)
            except (ValueError, TypeError):
                sanitized_p0.append(0.0)
        initial_guess = np.array(sanitized_p0, dtype=np.float64)

        # Sanitize bounds array if they exist
        if bounds is not None:
            try:
                lower_b = [float(v) if (v is not None and v != '') else -np.inf for v in bounds[0]]
                upper_b = [float(v) if (v is not None and v != '') else np.inf for v in bounds[1]]
                bounds = (lower_b, upper_b)
            except Exception as b_err:
                print(f"[DEBUG] Notice - Fallback handled during bounds cast: {b_err}")

        print(f"[DEBUG] Guess arrays sanitized and verified. len(p0)={len(initial_guess)}")

        # Process files
        for idx, file in enumerate(files):
            if stop_flag():
                if hasattr(app, "plot_queue"):
                    try:
                        while True: app.plot_queue.get_nowait()
                    except queue.Empty: pass
                return "STOPPED"

            stage_pos, Io, abs_fit_values, x_fit_values = preprocess_file(path, file, baseline, 
                                                                          x, x0_fit_start, 
                                                                          subsample_factor,
                                                                          x_interval_fit, 
                                                                          number_of_points, 
                                                                          subsampled)
            
            if abs_fit_values is None or x_fit_values is None:
                raise ValueError(f"File preprocessing returned None arrays for file: {file}")
                
            stage_positions.append(stage_pos)
            y_data_list.append(abs_fit_values)
            Io_list.append(Io)

        length_x_interval_fit = len(x_fit_values)

        # Combine data
        x_combined = np.tile(x_fit_values, len(files))
        y_combined = np.concatenate(y_data_list)
        print(f"[DEBUG] Merged Matrix Data -> total x shape: {x_combined.shape}, total y shape: {y_combined.shape}")

        print('\nStarting the FIT optimization...') 

        if stop_flag(): return "STOPPED"

        # Added exception handler specifically around the fit function to intercept our custom stop trap safely
        try:
            params, r_squared = fit_exponential_decay(x_combined, y_combined, p0=initial_guess,
                                                    bounds=bounds, length_x_interval_fit=length_x_interval_fit,
                                                    stop_flag=stop_flag
                                                )
        except (UserWarning, RuntimeError) as fit_err:
            if "STOPPED" in str(fit_err):
                print("🛑 Global Fit successfully cut short mid-optimization by the user.")
                if hasattr(app, "plot_queue"):
                    try:
                        while True: app.plot_queue.get_nowait()
                    except queue.Empty: pass
                return "STOPPED"
            raise fit_err

        if stop_flag(): return "STOPPED"

        print('\n\tOptimization phase completed successfully.')

        n_curves = (len(params) - 1) // 3
        A_fit = params[:n_curves]
        x0_fit = params[n_curves:2 * n_curves]
        tau_fit = params[2 * n_curves]
        y0_fit = params[2 * n_curves + 1:]

        print(f"\n[DEBUG] Optimization Results: tau={tau_fit:.4f}, R²={r_squared:.4f}")

        if wants_to_plot:
            if hasattr(app, "plot_queue"):
                print(f"[DEBUG] Dispatching {len(files)} layout configurations to Main Thread queue...")
                for i, file in enumerate(files):
                    if stop_flag():
                        try:
                            while True: app.plot_queue.get_nowait()
                        except queue.Empty: pass
                        return "STOPPED"

                    payload = {
                        "x_fit": x_fit_values,
                        "abs_fit": y_data_list[i],
                        "file": file,
                        "fit_params": (A_fit[i], x0_fit[i], tau_fit, y0_fit[i]),
                        "r_squared": r_squared
                    }
                    app.plot_queue.put(payload)

        if wants_to_plot and hasattr(app, "plot_queue"):
            while not app.plot_queue.empty():
                if stop_flag():
                    try:
                        while True: app.plot_queue.get_nowait()
                    except queue.Empty: pass
                    return "STOPPED"
                time.sleep(0.05)

        exit_payload = (stage_positions, Io_list, A_fit, x0_fit, tau_fit, r_squared)
        print(f"[DEBUG] Exit tuple successfully constructed. Number of elements: {len(exit_payload)}")
        
        return exit_payload

    except Exception as err:
        print("🚨 CRITICAL FAILURE DETECTED INSIDE BACKGROUND WORKER THREAD")
        traceback.print_exc()
        raise err