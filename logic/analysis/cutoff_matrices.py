# -*- coding: utf-8 -*-
"""
Created on Sun Jan  4 18:16:52 2026

@author: dario
"""
#logic\analysis\cutoff_matrices.py


# Array operations and numerical math structures
import numpy as np

# Spatial data plotting and color mapping visualizations
from logic.analysis.analysis_utils.plots_utils import plot_heatmap

# Application setting retention and persistence managers
from utils.last_setup_manager import save_last_setup

# Matrix slicing tools and region masking algorithms
from .analysis_utils.math_tools import (cut_matrix, cut_matrix_with_mask)

def apply_cutoff(app):
    '''It applies the cutoff limits to the Amplitude Matrix, 
    and then
    it uses that cut matrix as a mask 
    to cut off the false positives from the
    Lifetime Matrix'''
    def safe_float(num, default=None):
        try:
            return float(num)
        except ValueError:
            return default

    # Update the last_setup.json with cutoff values
    save_last_setup(app)

    # Recover global option
    IsGlobal = app.analysis_vars['global_tau'].get()
    

    # Recover matrices from analysis
    if not IsGlobal:       
        A_heatmap_matrix, tau_heatmap_matrix, _ = app.matrices
    else:
        A_heatmap_matrix, _ = app.matrices
        
    # setting default values as min and max of amplitude matrix
    A_low_cutoff_default = float(np.min(A_heatmap_matrix))
    A_high_cutoff_default = float(np.max(A_heatmap_matrix))    
    
    # Recover cutoff values
    A_low_cutoff, A_high_cutoff = safe_float ( app.analysis_vars['ampl_lower_limit'].get(), A_low_cutoff_default ),\
                                  safe_float (  app.analysis_vars['ampl_upper_limit'].get(), A_high_cutoff_default )
    
    
    # Recover x and z arrays
    x, z = app.xz_list
    
    # Apply the cut to the amplitude heatmap
    A_matrix_cut = cut_matrix(A_heatmap_matrix,
                              min_val=A_low_cutoff, max_val=A_high_cutoff)
    
    # Show Amplitude Heatmap
    plot_heatmap(app, A_matrix_cut, x, z,
                 f'Amplitude - w/Ampl-CUTOFFs = [{A_low_cutoff:.1e}, {A_high_cutoff:.1e}]',
                 'RdYlBu', fontsize=12, scientific=True, 
                 unit='ΔAo', decimals=2, max_ticks=10)


    if not IsGlobal:
        # Apply the Amplitude Heatmap as a mask to cut the Lifetime map
        tau_matrix_cut = cut_matrix_with_mask(tau_heatmap_matrix, A_heatmap_matrix,
                                                min_val=A_low_cutoff, max_val=A_high_cutoff)
        
        plot_heatmap(app, tau_matrix_cut, x, z,
                     f'Lifetime - w/Ampl-CUTOFFs = [{A_low_cutoff:.1e}, {A_high_cutoff:.1e}]',
                     'RdYlBu',  fontsize=12, scientific=True, 
                     unit='Lifetime (μs)', decimals=2, max_ticks=10) 