# -*- coding: utf-8 -*-
"""
Created on Fri Dec  5 18:32:53 2025

@author: Dario
"""
#logic\analysis\analysis_pipeline.py


# File path manipulation and directory tree matching
import os
from glob import glob

# Tabular data structures and CSV exporting matrices
import pandas as pd

# Logic for indipendent and global fit routines
from logic.analysis.fit_utils.fit_utils import prepare_common_fit_environment
from logic.analysis.fit_utils.Independent_fit import independent_fit_main
from logic.analysis.fit_utils.Global_fit import global_fit_main

# Spatial resolution processing and heat map graphics engines
from logic.analysis.analysis_utils.plots_utils import get_heatmap_matrix_from_data, plot_heatmap


# System browser dialogs and runtime layout logging alerts
from utils.file_manager import select_folder
from utils.functionality_manager import update_status


# %%  FIT ANALYSIS


def perform_analysis(app, params, stop_flag):
    # Early stop
    if stop_flag():  return "STOPPED"
    
    path = params["data_folder"]
    IsGlobal = params['global_tau']

    # reads all files in that selected folder with extension csv and store their names
    # pathNfiles = glob(path+'*.csv')
    if not path or not os.path.isdir(path):
        raise ValueError("Invalid folder path")
    else:
        pathNfiles = glob(os.path.join(path, "*.csv"))

    # pathNfiles = glob(os.path.join(path, '*.csv'))
    files = [file[len(path):] for file in pathNfiles]
    # sorting files by their name according to the number, not alphabetically as default
    sorted_file_names = sorted(files, key=lambda x: int(''.join(filter(str.isdigit, x))))

    # Common Fit Environment SETTINGS
    fit_env_settings = prepare_common_fit_environment(params, sorted_file_names)


    # Type of FIT
    if IsGlobal:
        type_Fit = 'Global - shared tau'
        print(f'\nFit mode is {type_Fit}')
        update_status(app,'analysis', f"Running {type_Fit} fit...", delay_ms=10)

        result = global_fit_main(app, fit_env_settings, params, stop_flag)
         
        if stop_flag():   return 'STOPPED'


        # Verify the sequence finished successfully and returned a complete 6-value data packet
        if result != 'STOPPED' and isinstance(result, tuple) and len(result) == 6:
            # Unpack the calculated curve fit metrics and target platform coordinates
            stage_positions, Io, A, x0, tau, r_squared = result
            # Signal the background thread pipeline to finalize and exit the runtime task
            app.end_task = True

    else:
        type_Fit = 'Indipendent'
        print(f'\nFit mode is {type_Fit}')
        update_status(app,'analysis', f"Running {type_Fit} fit...", delay_ms=10)
        Io, filename, tau, A, x0, r_squared = [], [], [], [], [], []
        
        result = independent_fit_main(app, fit_env_settings, params, stop_flag)
             
        if stop_flag():  return 'STOPPED'


        # Validate that the process finished naturally and returned the expected 3-element dataset
        if isinstance(result, tuple) and len(result) == 3 and result != 'STOPPED':
            # Unpack stage position coordinates, intensities, and results
            stage_positions, Io, results = result
            # Flag the task ended without error
            app.end_task = True


        # Data Organization in lists
        for result in results:
            filename.append(result[0])
            tau.append(result[1])
            A.append(result[2])
            x0.append(result[3])
            r_squared.append(result[4])
            

    return A, Io, x0, tau, r_squared, stage_positions, sorted_file_names

    # %% DATA VISUALIZATION


def build_heatmaps(app, A,  tau, Io, stage_positions, IsGlobal):
    # Building the axes labels for heatmaps
    A_heatmap_matrix, x, z = get_heatmap_matrix_from_data(values=A, positions=stage_positions)
    Io_heatmap_matrix, x, z = get_heatmap_matrix_from_data(values=Io, positions=stage_positions)
    if not IsGlobal:
        tau_heatmap_matrix, x, z = get_heatmap_matrix_from_data(
            values=tau, positions=stage_positions)

    # Plotting heatmaps
    # Amplitudes
    plot_heatmap(app, A_heatmap_matrix, x, z, 'Amplitude', 'RdYlBu',
                 fontsize=12, scientific=True, unit='ΔAo',
                 decimals=2, max_ticks=10)
    # Lifetimes
    if not IsGlobal:
        plot_heatmap(app, tau_heatmap_matrix, x, z, 'Lifetime', 'RdYlBu',
                     fontsize=12, scientific=True, unit='Lifetime (μs)',
                     decimals=2, max_ticks=10)
    # Intensities
    plot_heatmap(app, Io_heatmap_matrix, x, z, 'Transmitted Intensity', 'RdYlBu',
                 fontsize=12, scientific=True, unit='Signal (V)',
                 decimals=2, max_ticks=10)
    
    if not IsGlobal:
        #if the fit is not global, tau_matrix exist
        heatmap_matrices = [A_heatmap_matrix, tau_heatmap_matrix, Io_heatmap_matrix]
    else:
        heatmap_matrices = [A_heatmap_matrix, Io_heatmap_matrix]
    return heatmap_matrices, [x,z]

# %% SAVING OUTPUT - old automatic w/ checkbox


def save_results_output(app, params,
                        A,  tau, Io, r_squared, stage_positions,
                        matrices, filenames):
    '''Original version for saving automaticly via checkboxes'''
    # Recover input from GUI
    # add another button to chose where to save output and retrive it here
    path = params["data_folder"]
    IsGlobal = params['global_tau']
    OriginFile, MatrixFile = params["SaveOriginLab"], params["SaveMatrix"]
    # Unpack matrices
    A_heatmap_matrix,  tau_heatmap_matrix, Io_heatmap_matrix = matrices

    if IsGlobal:
        type_Fit = 'Global - shared tau'
    else:
        type_Fit = 'Indipendent'

    if OriginFile:
        # creating the axes
        x_axis = [stage_positions[i][0] for i in range(len(stage_positions))]
        z_axis = [stage_positions[i][1] for i in range(len(stage_positions))]

        originData = pd.DataFrame({'Filename': filenames,
                                   'x (mm)': x_axis, 'z (mm)': z_axis,
                                   'Io': Io, 'A': A,  'tau': tau, 'r_squared': r_squared})
        originData.to_csv(
            path+f'Results_OriginLab_style_Fit_{type_Fit}.txt', index=False, header=True, sep=',')
        print('\n Data saved. \n\tYou will find tem in the same folder selected before for the data')

        # Save DataFrames to text file (e.g. to be opened with Matlab)
    if MatrixFile:
        pd.DataFrame(A_heatmap_matrix).to_csv(
            path+'A_matrix.txt', index=False, header=False, sep=',')

        pd.DataFrame(Io_heatmap_matrix).to_csv(
            path+'Io_matrix.txt', index=False, header=False, sep=',')
        
        if not IsGlobal:
            pd.DataFrame(tau_heatmap_matrix).to_csv(
                path+'tau_matrix.txt', index=False, header=False, sep=',')

        print('\n Data saved. \n\tYou will find tem in the same folder selected before for the data')
# %% SAVE OUTPUT on button press


def save_analysis_outputs(app):       

    path, folder_name = select_folder() 

    # unpack analysis results
    A, Io, _, tau, r_squared, stage_positions, filenames = app.analysis_results 

    # Unpack matrices
    A_heatmap_matrix,  tau_heatmap_matrix, Io_heatmap_matrix = app.matrices
    
    IsGlobal = app.analysis_vars['global_tau'].get()

    if IsGlobal:
        type_Fit = 'Global - shared tau'
    else:
        type_Fit = 'Indipendent'

    # === Save OriginLab-like txt output ===
    # creating the axes
    x_axis = [stage_positions[i][0] for i in range(len(stage_positions))]
    z_axis = [stage_positions[i][1] for i in range(len(stage_positions))]

    originData = pd.DataFrame({'Filename': filenames,
                               'x (mm)': x_axis, 'z (mm)': z_axis,
                               'Io': Io, 'A': A,  'tau': tau, 'r_squared': r_squared})
    originData.to_csv(
        path+f'Results_OriginLab_style_Fit_{type_Fit}.txt', index=False, header=True, sep=',')
    print('\nOriginaLab-like Data saved.')
    
    # === Save DataFrames to text file (e.g. to be opened with Matlab) ===
    pd.DataFrame(A_heatmap_matrix).to_csv(
        path+'A_matrix.txt', index=False, header=False, sep=',')

    pd.DataFrame(Io_heatmap_matrix).to_csv(
        path+'Io_matrix.txt', index=False, header=False, sep=',')

    if not IsGlobal:
        pd.DataFrame(tau_heatmap_matrix).to_csv(
            path+'tau_matrix.txt', index=False, header=False, sep=',')

    print('Matrix-like Data saved.')

    update_status(app,'analysis', f'Outputs saved in folder:  {folder_name}.', delay_ms=500)