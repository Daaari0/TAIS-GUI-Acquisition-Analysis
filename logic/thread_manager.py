# -*- coding: utf-8 -*-
"""
Created on Wed Jan 21 10:54:28 2026

@author: dario
"""

# logic/thread_manager.py

import threading
from utils.functionality_manager import update_status


class StopFlag:
    """
    A simple, explicit STOP flag for threaded acquisition.
    The acquisition thread checks it, the STOP button sets it.
    """
    def __init__(self):
        self.stop = False

    def __call__(self):
        return self.stop

def set_button_to_stop(app, panel):
    app.run_button[panel].configure(
        text="STOP",
        fg_color="red",
        hover_color="#aa0000",
        command=lambda: stop_button_pressed(app, panel)
    )
    app.update_idletasks()

def stop_button_pressed(app, panel_name):
    # Trigger the new StopFlag
    for flag_attr in ("scope_stop_flag", "tais_stop_flag"):
        if hasattr(app, flag_attr):
            getattr(app, flag_attr).stop = True

    update_status(app, panel_name, "Stopping...", delay_ms=5)

    # Disable STOP button to prevent double-clicks
    app.run_button[panel_name].configure(
        text="Stopping...",
        state="disabled",
        fg_color="red",
        hover_color="red",
        text_color="white"
    )

    app.update_idletasks()


def set_button_to_run(app, panel, acq_logic, btn_text='Run Acquisition'):
    """Resets the UI button to its active 'Run' state with updated styles and logic."""
    # Update text, interactive colors, and the click callback for the target button
    app.run_button[panel].configure(
        text=btn_text,
        fg_color=app.pop_colour(app.base_colors, 1.5),      # Ready accent color
        hover_color=app.pop_colour(app.base_colors, 0.5),   # Muted hover color
        command=lambda: acq_logic(app),                    # Bind acquisition logic
    )


def run_thread(app, task_logic, finish_logic):
    """
    A minimal thread manager dedicated to oscilloscope acquisition.

    - task_logic(app, stop_flag) runs in a worker thread
    - finish_logic(app, status, result) runs on the Tkinter main thread

    Returns:
        stop_flag (StopFlag): so the STOP button can set stop_flag.stop = True
    """

    stop_flag = StopFlag()

    def thread_wrapper():
        try:
            result = task_logic(app, stop_flag)
            if result == "STOPPED":
                status = "STOPPED"
            else:
                status = "DONE"
                
        except Exception as e:
            result = e
            status = "ERROR"
        finally:
            # Always run finish logic on the main Tkinter thread
            app.after(0, lambda: finish_logic(app, status, result))

    threading.Thread(
        target=thread_wrapper,
        daemon=True,
        name="OscilloscopeWorker"
    ).start()
    

    return stop_flag