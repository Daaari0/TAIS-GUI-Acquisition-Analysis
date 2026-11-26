# -*- coding: utf-8 -*-
"""
Created on Sat Nov 15 20:34:28 2025

@author: Dario
"""

#logic/analysis/analysis_utils/plots_utils.py

import seaborn as sns
import numpy as np
import time

from matplotlib.figure import Figure
import matplotlib.ticker as ticker

from utils.plot_manager import add_plot
from logic.analysis.fit_utils.fit_utils import exp_decay


# %% Visualization functions 

def get_heatmap_matrix_from_data(values, positions):
    """Build the heatmap amtrix with the stage positions 
    and the values of amplitude, Io o any array of interest"""

    # Extract unique x and z values
    x_vals = sorted(set(pos[0] for pos in positions))
    z_vals = sorted(set(pos[1] for pos in positions))

    # Create a grid initialized with NaNs
    heatmap_matrix = np.full((len(z_vals), len(x_vals)), np.nan)

    # Fill the matrix with values
    for (x, z), val in zip(positions, values):
        x_idx = x_vals.index(x)
        z_idx = z_vals.index(z)
        heatmap_matrix[z_idx, x_idx] = val

    return heatmap_matrix, x_vals, z_vals


def plot_heatmap(app, dataMatrix, x, z, title, colormap,
                 fontsize=12, scientific=True, unit=None,
                 decimals=2, max_ticks=10):

    fig = Figure(figsize=(8, 5), dpi=250, constrained_layout=True) #old figure generation

    ax = fig.add_subplot(111)

    # Plot heatmap without forcing tick labels
    sns.heatmap(dataMatrix, cmap=colormap, cbar=True,
                xticklabels=False, yticklabels=False, ax=ax)
    # plt.title(title)
    ax.set_title(title)

    # plt.xlabel('x (mm)')
    ax.set_xlabel("Time (s)")
    # plt.ylabel('z (mm)')
    ax.set_ylabel("Signal")

    # --- Set axis limits to real values ---
    ax.set_xlim(0, len(x))
    ax.set_ylim(0, len(z))

    # --- Replace ticks with evenly spaced real values ---
    ax.set_xticks(np.linspace(0.5, len(x)-0.5, max_ticks))  # center of cells
    ax.set_xticklabels(np.linspace(x[0], x[-1], max_ticks).round(decimals))

    ax.set_yticks(np.linspace(0.5, len(z)-0.5, max_ticks))
    ax.set_yticklabels(np.linspace(z[0], z[-1], max_ticks).round(decimals))

    # --- Colorbar formatting ---
    cbar = ax.collections[0].colorbar
    if scientific:
        cbar.formatter = ticker.ScalarFormatter(useMathText=True)
        cbar.formatter.set_powerlimits((-2, 2))
    else:
        cbar.formatter = ticker.FuncFormatter(lambda val, _: f"{val:.{decimals}f}")
    cbar.update_ticks()
    cbar.ax.tick_params(labelsize=fontsize)

    if unit:
        cbar.set_label(unit, fontsize=fontsize, rotation=90, labelpad=10)

    add_plot(app,panel='analysis', fig=fig)
    app.update_idletasks()  # or app.update()
    time.sleep(0.05)  # 50 ms pause
    




def plot_fit_results(app, x_fit_values, y_values, file_label, A, x0, tau, y0, r_squared=None):
    import time
    """Plot fitted curve against experimental data."""
    fig = Figure(figsize=(6, 4))
    ax = fig.add_subplot(111)

    # Scatter plot of data
    ax.scatter(x_fit_values, y_values, s=5, label=file_label)

    # Fit curve
    ax.plot(x_fit_values,
            exp_decay(x_fit_values, A, x0, tau, y0),
            linestyle='--', color='red',
            label=f'Fit (τ={tau:.2f} A={A:.1e})'
            + (f"\n→ R²={r_squared:.3f}" if r_squared is not None else "")
            )

    ax.set_title('ABS Curve and Fit')
    ax.set_xlabel('Time (µs)')
    ax.set_ylabel('ΔA')
    ax.legend(loc="upper right", fontsize=7, frameon=True, framealpha=0.6)

    add_plot(app, panel='analysis', fig=fig)

    # Force full rendering
    app.canvas_widget.draw()
    app.canvas_widget.flush_events()

    # Let GUI breathe
    app.update_idletasks()  # or app.update()
    # app.after(50, app.update_idletasks)  # wait ~50 ms before refreshing
    time.sleep(0.05)  # 50 ms pause