# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 11:37:30 2025

@author: Dario
"""
#logic\analysis\fit_utils\fit_utils.py


import ast
import numpy as np
from scipy.optimize import curve_fit

from logic.analysis.analysis_utils.user_n_files_utils import (extract_signal_from_csv,
                                                                    extract_parameters_from_csv                                                                    )
from logic.analysis.analysis_utils.math_tools import (calculate_Io,
                                                            calculate_abs,
                                                            smoothNsubsample,
                                                            subsample )


def exp_decay(x, A, x0, tau, y0):
    return A * np.exp(-(x - x0) / tau) + y0


def fit_exp_decay(x, abs_values, p0, bounds):
    ''' popt,pcov =curve_fit(model_f,x_data,y_data, p0=[par1_guess,par2_guess,par3_guess])
     popt is a array of the optimal parameters
     pcov is the covariance matrix of the parameters,
     the sigma for each parameter is the sqrt of the values on the diagonal '''
    
    #  Strict numeric array type enforcement
    # If p0 contains strings from GUI text boxes, this forces them into pure float64 values.
    p0 = np.asarray(p0, dtype=np.float64)
    
    # Ensure inputs are clean float configurations
    x = np.asarray(x, dtype=np.float64)
    abs_values = np.asarray(abs_values, dtype=np.float64)

    try:
        if bounds is not None:
            # fit with constraints on parameters
            print('DEBUG: Calling curve_fit WITH bounds')
            popt, pcov = curve_fit(exp_decay, x, abs_values, p0, bounds=bounds)
        else:
            # Fit without bounds
            print('DEBUG: Calling curve_fit WITHOUT bounds')
            popt, pcov = curve_fit(exp_decay, x, abs_values, p0)
            print('DEBUG: Successfully cleared curve_fit optimization!')
            
    except Exception as e:
        # Capture any math engine failures or overflow errors safely
        print("\n" + "="*50)
        print("🚨 SciPy Optimization Engine Failed on this file!")
        print(f"Reason: {type(e).__name__} -> {e}")
        print(f"Sent p0 guess values: {p0}")
        print("="*50 + "\n")
        # Re-raise standard exception so the independent loop handles it gracefully with a None row fallback
        raise RuntimeError(f"SciPy engine crash: {e}")

    residuals = abs_values - exp_decay(x, *popt)
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((abs_values - np.mean(abs_values))**2)
    r_squared = 1 - (ss_res / ss_tot)
    return popt, r_squared


def calc_r_squared(x_combined, y_combined, combined_model, params):
    residuals = y_combined - combined_model(x_combined, *params)
    ss_res = np.sum(residuals**2)
    ss_tot = np.sum((y_combined - np.mean(y_combined))**2)
    r_squared = 1 - (ss_res / ss_tot)
    return r_squared


def prepare_common_fit_environment(params, files):
    path = params["data_folder"]
    default_x0_fit_start = float(params["x0"])
    IsSubsampled = params['smoothing']
    default_subsample_factor = int(params['subsample_factor'])
    YesBaseline = params['subtract_baseline']
    baseline_file = params.get("BaselineFile", None)

    y_baseline = None
    if YesBaseline:
        print('\nSelecting BASELINE folder')
        y_baseline = extract_signal_from_csv(baseline_file)
    else:
        print('\nNo Baseline will be use.')

    x0_fit_start = default_x0_fit_start

    # IsSubsampled = ask_User('Want to subsample the data?')
    if IsSubsampled:
        subsample_factor = params['subsample_factor']
    else:
        subsample_factor = default_subsample_factor

    acq_params = extract_parameters_from_csv(path + files[0])
    timeStart = float(acq_params['timeStart'])
    timeStop = float(acq_params['timeStop'])
    # time_scale_oscilloscope = float(acq_params['TIME_DIV'])
    number_of_points = int(acq_params['RecordLength'])

    x = np.linspace(timeStart, timeStop, number_of_points) * 1e+6
    x_interval_fit = x[x >= x0_fit_start]

    print(f"\n\tx0_fit_start: {x0_fit_start}, subsample_factor: {subsample_factor}")

    wants_to_plot = params['show_fit']

    return {
        "path": path,
        "files": files,
        "YesBaseline": YesBaseline,
        "y_baseline": y_baseline,
        "x0_fit_start": x0_fit_start,
        "IsSubsampled": IsSubsampled,
        "subsample_factor": subsample_factor,
        "x": x,
        "x_interval_fit": x_interval_fit,
        "number_of_points": number_of_points,
        "wants_to_plot": wants_to_plot
    }


def preprocess_file(path, file, baseline, x, x0_fit_start, subsample_factor, x_interval_fit, number_of_points, subsampled):
    """Load and preprocess a single file for fitting."""
    y_values = extract_signal_from_csv(path + file)
    if baseline is not None:
        y_values = y_values - baseline

    acq_params = extract_parameters_from_csv(path + file)
    stage_position = tuple(map(float, ast.literal_eval(acq_params['Stage position (x,z)'])))

    Io = calculate_Io(y_values, record_length=number_of_points)
    abs_values = calculate_abs(Io, y_values)

    if subsampled:
        abs_fit_values = smoothNsubsample(abs_values[x >= x0_fit_start], subsample_factor)
        x_fit_values = subsample(x_interval_fit, subsample_factor)
    else:
        abs_fit_values = abs_values[x >= x0_fit_start]
        x_fit_values = x_interval_fit

    return stage_position, Io, abs_fit_values, x_fit_values


def build_initial_guess_and_bounds(params, n_curves=1):
    """Construct initial guesses and bounds for fitting."""
    
    apply_contrains = params['enable_bounds'] 
    
    x0_bounds = (-1e-5, 1e-5)
    y0_bounds = (-1e-4,  1e-4)

    y0_first_guess = params['guess_y0']
    x0_first_guess = params['guess_x0']

    tau_first_guess = params['guess_tau']
    tau_bounds = (params["tau_min"],     params["tau_max"])

    A_first_guess = params['guess_ampl']
    A_bounds = (params['ampl_min'],    params['ampl_max'])

    initial_guess = [A_first_guess] * n_curves + [x0_first_guess] * \
        n_curves + [tau_first_guess] + [y0_first_guess] * n_curves
    
    if apply_contrains:
        lower_bounds = [A_bounds[0]] * n_curves + [x0_bounds[0]] * \
            n_curves + [tau_bounds[0]] + [y0_bounds[0]] * n_curves
        upper_bounds = [A_bounds[1]] * n_curves + [x0_bounds[1]] * \
            n_curves + [tau_bounds[1]] + [y0_bounds[1]] * n_curves
        bounds = (lower_bounds, upper_bounds)
    else:
        bounds=None

    return initial_guess, bounds