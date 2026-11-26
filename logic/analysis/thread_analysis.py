#logic/analysis/thread_analysis.py

# Logic to run anaylysis in thread and analysis-related functions
from logic.thread_manager import run_thread, set_button_to_stop
from logic.analysis.analysis_pipeline import perform_analysis, build_heatmaps

# Panel freeze functions and save settings onto last setup file and plots deletion
from utils.functionality_manager import freeze_panel, unfreeze_panel, update_status
from utils.last_setup_manager import save_last_setup
from utils.plot_manager import delete_all_plots

import queue

def run_Analysis(app):
    print('\nButton "Run Analysis" pressed')

    # This invokes the trash bin button logic on refresh/start to clean plots
    try:
        delete_all_plots(app, 'analysis')
        print("Success: Old plots cleared.")
    except Exception as e:
        print(f"Notice: Automated plot wipe fell back. Details: {e}")

    # Flush old data queue packets
    if hasattr(app, "plot_queue") and app.plot_queue is not None:
        try:
            while True:
                app.plot_queue.get_nowait()
        except queue.Empty:
            pass
    else:
        app.plot_queue = queue.Queue()


    save_last_setup(app)

    # Snapshot params on the main (Tk) thread
    params = {k: (v.get() if hasattr(v, "get") else v)
              for k, v in app.analysis_vars.items()}
    params = dict(params) 

    # Freeze UI and arm STOP
    freeze_panel(app.panel_container, skip_widgets=[app.run_button['analysis']])
    set_button_to_stop(app, panel='analysis')
    update_status(app, 'analysis', "Analysis running...", delay_ms=5)

    # ---------- Worker (no Tk access) ----------
    def analysis_task_logic(app, stop_flag, _params=params):
        if stop_flag():   return "STOPPED"

        # Expecting: (A, Io, _, tau, r_squared, stage_positions, filenames)
        results = perform_analysis(app, _params, stop_flag)

        if stop_flag():   return "STOPPED"

        # Validate the shape expected by your saving code
        if isinstance(results, tuple) and len(results) == 7 and results != "STOPPED":
            return results  # return the full 7-tuple unmodified

        raise RuntimeError("Unexpected analysis result format from perform_analysis")

    # ---------- Finish (Tk main thread; safe to touch app/UI) ----------
    def analysis_finish_logic(app, status, results):
        # Make the button become "Refresh Panel"
        app.run_button['analysis'].configure(
            text="Refresh Panel",
            command=lambda: app.panels["Analysis"].rebuild(),
            fg_color="#006400",
            hover_color="#228B22",
            text_color="white",
            state="normal"
        )

        print(f"[DEBUG] status = {status}")

        if status == "STOPPED":
            update_status(app, 'analysis', "Stop requested, panel ready to refresh.", delay_ms=10, tag="warning")
            return

        if status == "ERROR":
            update_status(app, 'analysis', "An error occurred. Please refresh the panel.", delay_ms=10, tag="error")
            return


        # -------- DONE --------
        # results is the full 7-tuple your saver expects
        A, Io, _, tau, r_squared, stage_positions, filenames = results

        # Persist the full tuple for other subpanels (e.g., saving)
        app.analysis_results = results               # full 7-tuple


        # Unfreeze the UI as you do in your flow
        unfreeze_panel(app.right_panel['analysis'], skip_widgets=[app.showfit_cb])
        unfreeze_panel(app.panel_container,       skip_widgets=[app.showfit_cb])

        if hasattr(app, "analysis_controls_frame"):
            app.analysis_controls_frame.grid_remove()
        if hasattr(app, "showfit_cb"):
            app.showfit_cb.pack_forget()
        if hasattr(app, "cutoff_frame"):
            app.cutoff_frame.grid()

        update_status(app, 'analysis', "✅ Fit done. Showing heatmaps...", delay_ms=10)

        # Build heatmaps using the pieces you need
        app.matrices, app.xz_list = build_heatmaps(
            app, A, tau, Io, stage_positions,
            IsGlobal=params.get('global_tau', False)
        )

        update_status(
            app, 'analysis',
            "Analysis complete.\nSave Plots & Maps, Apply Cutoff or Refresh for a new analysis.",
            delay_ms=50
        )


    # Start worker and keep a handle to the stop flag for the STOP button
    app.scope_stop_flag = run_thread(
        app,
        task_logic=analysis_task_logic,
        finish_logic=analysis_finish_logic
    )