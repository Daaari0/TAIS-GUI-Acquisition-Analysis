# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 20:38:16 2025

@author: Dario
"""
#logic\analysis\analysis_utils\user_n_files_utils.py


import numpy as np


#%% Get data and parameters from csv

def extract_signal_from_csv(filepath):
    """
    Reads a CSV-like file and extracts the signal data following the 'Signal (V)' header.
    Returns:
        List[float]: A list of signal values as floats.
    """
    signal_data = []
    with open(filepath, 'r') as file:
        lines = file.readlines()

        # Find the index of the line containing 'Signal (V)'
        signal_start_index = None
        for i, line in enumerate(lines):
            if line.strip().lower() == 'signal (v)':
                signal_start_index = i + 1
                break

        # If 'Signal (V)' was found, extract the signal values
        if signal_start_index is not None:
            for line in lines[signal_start_index:]:
                line = line.strip()
                if line:  # Skip empty lines
                    try:
                        signal_data.append(float(line))
                    except ValueError:
                        pass  # Skip lines that can't be converted to float
        else:
            raise ValueError("'Signal (V)' header not found in the file.")

    data = np.array(signal_data)
    return data


def extract_parameters_from_csv(filepath):
    """
    Reads a CSV-like file and extracts all parameters before the 'Signal (V)' header.
    Returns:
        Dict[str, str]: A dictionary of parameter names and their values.
    """
    parameters = {}
    with open(filepath, 'r') as file:
        for line in file:
            line = line.strip()
            if line.lower() == 'signal (v)':
                break  # Stop reading once we reach the signal data
            if '=' in line:
                key, value = line.split('=', 1)
                parameters[key.strip()] = value.strip()

    return parameters