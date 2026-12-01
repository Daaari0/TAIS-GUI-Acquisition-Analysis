# -*- coding: utf-8 -*-
"""
Created on Mon Dec 22 14:02:26 2025

@author: dario
"""
# panels/subpanels/plot_run_btn.py


import customtkinter as ctk


def build_plot_panel(app, parent_frame, panel, 
                     acq_logic, btn_text='Run Acquisition'):
    """
    Build the right-side panel containing:
    - plot frame
    - status box
    - run acquisition button
    """

    app.right_panel[panel] = ctk.CTkFrame(parent_frame, fg_color="transparent")
    app.right_panel[panel].grid(row=0, column=1, sticky="nsew", padx=20, pady=10)

    # Plot area
    app.plot_frame[panel] = ctk.CTkFrame(app.right_panel[panel],
                                            width=640,
                                            height=400,
                                            fg_color="black",
                                            corner_radius=8
                                        )
    app.plot_frame[panel].pack(pady=(0, 10)) 
    
    # Status box / panel-linked
    app.status_box[panel] = ctk.CTkTextbox(
        app.right_panel[panel],
        width=640,
        height=70,#60,
        font=ctk.CTkFont(size=14),
        wrap="word"
    )
    app.status_box[panel].pack(pady=(0, 15))

    app.status_box[panel].tag_config("normal")
    app.status_box[panel].tag_config("error", foreground="red")
    app.status_box[panel].tag_config("success", foreground="green")
    app.status_box[panel].tag_config("warning", foreground="orange")

    if panel=='oscilloscope':
        app.status_box[panel].insert("end", "Select parameters and Run Acquisition.")
    elif panel== 'tais':
            app.status_box[panel].insert('end',"Select Coordinates and Run Acquisition.\n\n📌 Note: Configure Oscilloscope settings in its panel before proceeding.")
    elif panel=='analysis':
        app.status_box[panel].insert("end", "Select parameters and Run Analysis.\n")
    elif panel=='stage':
        app.status_box[panel].insert("end", "Select coordinates (x, z) and Move Stage to position.\n")

    app.status_box[panel].configure(state="disabled")
    
    if panel=='tais':  
        # Render the Button after the progress bar

        # Row frame for progressbar after plot and mgs area
        bar_frame = ctk.CTkFrame(app.right_panel['tais'], fg_color="transparent")
        bar_frame.pack(pady=10, padx=20, fill='x')
        
        progress = ctk.CTkProgressBar(bar_frame, width=640)
        progress.pack(pady=(0, 10), fill='x')
        progress.set(0)
        
        app.tais_progressbar = progress

    # Row fram for buttons after plot area
    button_row = ctk.CTkFrame(app.right_panel[panel], fg_color="transparent")
    button_row.pack(pady=10)
    
    #Run Button
    # Import from main panel the function to run when btn is pressed
    app.run_button[panel] = ctk.CTkButton(button_row,
                                    text=btn_text,
                                    command=lambda: acq_logic(app),
                                    fg_color=app.pop_colour(app.base_colors, 1.5),
                                    hover_color=app.pop_colour(app.base_colors, 0.5)
                                    )

    app.run_button[panel].pack(pady=10)
    
    
    return button_row
