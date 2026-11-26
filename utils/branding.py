# utils\branding.py

import customtkinter as ctk

def add_branding(app):
    """
    Places big logo and text in the middle of the screen, of the panel container
    """
    # Centered logo
    app.logo_label = ctk.CTkLabel(app.panel_container, image=app.logo_image, text="")
    app.logo_label.place(relx=0.5, rely=0.5, anchor="center")

    # Frame for text under the logo
    app.branding_text_frame = ctk.CTkFrame(app.panel_container, fg_color="transparent")
    app.branding_text_frame.place(relx=0.5, rely=0.87, anchor="center")
 
    # Big "TAIS" title
    app.footer_title = ctk.CTkLabel(
        app.branding_text_frame,
        text="TAIS",
        font=ctk.CTkFont(size=40, weight="bold")
    )
    app.footer_title.pack()
    
    # Smaller subtitle with same width as logo
    app.footer_subtitle = ctk.CTkLabel(
        app.branding_text_frame,
        text="Transient Absorption Imaging System",
        font=ctk.CTkFont(size=22),
        width=400,
        anchor="center"
    )
    app.footer_subtitle.pack()


def clear_branding(app):
    """
    Remove the big logo and text in the middle of the screen
    """
    if hasattr(app, "logo_label") and app.logo_label.winfo_exists():
        app.logo_label.destroy()

    if hasattr(app, "branding_text_frame") and app.branding_text_frame.winfo_exists():
        app.branding_text_frame.destroy()


def add_footer(app):
    """
    Places the footer logo in the bottom-right corner of the panel container.
    """
    # Remove any existing footer first
    if hasattr(app, "footer_frame"):
        app.footer_frame.destroy()

    # Create a frame at bottom-right
    app.footer_frame = ctk.CTkFrame(app.panel_container, fg_color="transparent")
    app.footer_frame.place(relx=0.98, rely=0.98, anchor="se")

    # Combined logo + text label
    app.footer_logo = ctk.CTkLabel(
        app.footer_frame,
        image=app.footer_logo_image,
        text="TAIS",
        compound="top",
        font=ctk.CTkFont(size=15, weight="bold"),
        padx=5,
        pady=5,
        fg_color="transparent"
    )
    app.footer_logo.pack()


def clear_footer(app):
    """
    Remove the little footer in the bottom-right corner
    """
    # Footer frame (bottom-right)
    if hasattr(app, "footer_frame") and app.footer_frame.winfo_exists():
        app.footer_frame.destroy()