# -*- coding: utf-8 -*-
"""
Created on Wed Jan 14 11:14:23 2026

@author: dario
"""
#logic\tais_acquisition\grid_calculation.py


from decimal import Decimal, ROUND_HALF_UP
from utils.scpi_mapping import convert_input_to_SCPI
from logic.oscilloscope_acquisition.acquisition_manager import dynamic_wait_time


def expected_time(points_total, NUM_AVERAGE, LASER_REPETITION_RATE_Hz):
    #hardcoded waits: 0.1 for stage stabilization, 0.5 shutter opening,
        #1 for any unconsired delayes like saving data (may change drasticily with record length of waveform)
    acq_time_per_pixel = (1.6 + NUM_AVERAGE * 1/LASER_REPETITION_RATE_Hz) * 1.1  # + buffer 10%

    # dynamic_wait_time(NUM_AVERAGE) estimation for average seg.history
    avg_time_per_pixel = dynamic_wait_time(NUM_AVERAGE)
    
    total_time = points_total * (avg_time_per_pixel + acq_time_per_pixel)

    return total_time


def format_duration(seconds):
    seconds = int(round(seconds))

    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}min {secs}s" if secs else f"{minutes}min"
    elif seconds < 86400:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}h {minutes}min" if minutes else f"{hours}h"
    else:
        days = seconds // 86400
        hours = (seconds % 86400) // 3600
        return f"{days}d {hours}h" if hours else f"{days}d"


def decimal_range(start, stop, step, include_upper=True):
    """
    Generate a sequence of decimal numbers from start to stop,
    with a given step size. Endpoints are included with rounding
    consistent to the step size.
    """

    # Convert inputs to Decimal to avoid floating-point errors
    start = Decimal(str(start))
    stop = Decimal(str(stop))
    step = Decimal(str(step))

    # Compute how many steps fit between start and stop
    #    Use integer conversion with rounding to avoid precision issues
    n_steps = int(((stop - start) / step).to_integral_value(rounding=ROUND_HALF_UP))

    # If we want to include the upper bound, add one more step
    if include_upper:
        n_steps += 1

    # Generate each value in the sequence
    values = []
    for i in range(n_steps):
        value = start + step * i
        values.append(value)

    # Round the value to the same decimal precision as the step
    values = [float(value.quantize(step, rounding=ROUND_HALF_UP)) for value in values]

    return values


def stage_grid_size(x_bounds, z_bounds, step_sizes, include_upper=True):
    """
    Calculates the number of stage points based on bounds and step sizes,
    using decimal_range to ensure consistency.
    """
    # Generate sequences with decimal_range
    x_points = list(decimal_range(x_bounds[0], x_bounds[1], step_sizes[0], include_upper))
    z_points = list(decimal_range(z_bounds[0], z_bounds[1], step_sizes[1], include_upper))

    # Count them
    x_count = len(x_points)
    z_count = len(z_points)
    total_points = x_count * z_count

    return x_count, z_count, total_points



def update_scan_info(app, info_box):
    """Update the scan grid info box based on TAIS inputs."""

    # Extract values safely
    keys = ["x1", "x2", "x_step", "z1", "z2", "z_step"]
    values = {k: app.tais_vars[k].get() for k in keys}
    

    # Check for empty or zero-step values
    if any(v == "" or v is None for v in values.values()):
        text = "Enter all values to compute grid"
        print('\n', text) # print for devloper
    elif values["x_step"] == 0 or values["z_step"] == 0:
        text = "Step size cannot be zero"
        print('\n', text) # print for devloper
    else:
        try:
            x1, x2 = float(values["x1"]), float(values["x2"])
            z1, z2 = float(values["z1"]), float(values["z2"])
            dx, dz = float(values["x_step"]), float(values["z_step"])

            x_bounds   = (x1, x2)
            z_bounds   = (z1, z2)
            step_sizes = (dx, dz)
            
            x_count, z_count, total_points = stage_grid_size(x_bounds, z_bounds, step_sizes, include_upper=True)
            
            settings = convert_input_to_SCPI(app.scope_vars) 
            
            acq_time = expected_time(total_points, settings['number_of_averages'], settings['laser_repetition_rate_hz']  )

            text = (
                f"Grid points: {x_count}x{z_count} = {total_points}\n"
                f"Estimated time: {format_duration(acq_time)}"
            )
            print('\n', text) # print for devloper

        except Exception:
            text = "Invalid numeric input"
            print('\n', text) # print for devloper


    # Update CTkTextbox
    info_box.configure(state="normal")
    info_box.delete("0.0", "end")
    info_box.insert("end", text)
    info_box.configure(state="disabled")
    