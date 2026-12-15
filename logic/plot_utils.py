# -*- coding: utf-8 -*-
"""
Created on Wed Jan 14 09:31:10 2026

@author: dario
"""
#logic\plot_utils.py


import matplotlib.pyplot as plt
from utils.plot_manager import add_plot
import time

def plot_waveform(app, panel_name, samples, time_per_div, title='Oscilloscope Waveform'):
    """
    Plots waveform data using matplotlib.
    
    Parameters:
    - samples: list of voltage values
    - time_per_div: horizontal scale in seconds per division
    - title: plot title
    """
    total_time = time_per_div * 10
    time_axis = [i * (total_time / len(samples)) - time_per_div for i in range(len(samples))]
    
    app.scope_fig = plt.figure(figsize=(10, 4))  
    
    # Store original size
    #app.fig_orig_size = app.scope_fig.get_size_inches().copy() #FIXME commented

    plt.plot(time_axis, samples, color='blue', linewidth=1)
    plt.title(title)
    plt.xlabel('Time (s)')
    plt.ylabel('Voltage (V)')
    plt.grid(True)
    plt.tight_layout()
    
    add_plot(app, panel=panel_name, fig=app.scope_fig, replace=True) 
    
    # Force full rendering
    app.canvas_widget.draw()
    app.canvas_widget.flush_events()
    
    # Let GUI breathe
    app.update_idletasks()  # or app.update()
    # app.after(50, app.update_idletasks)  # wait ~50 ms before refreshing
    time.sleep(0.05)  # 50 ms pause
