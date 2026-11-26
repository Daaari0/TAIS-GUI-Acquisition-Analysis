# -*- coding: utf-8 -*-
"""
Created on Sun Dec  7 16:52:03 2025

@author: Dario
"""
# utils\theme_utils.py


import colorsys
import customtkinter as ctk


def adjust_brightness(base_colors, factor=1.2):
    '''
    """Get theme color and make it pop by boosting saturation and contrast."""

    Map theme color to nearest pure primary (red, green, blue),
    then adjust brightness with factor.
    
    factor < 1.0 → darker
    factor > 1.0 → lighter
    '''

    # Choose depending on current mode
    index = 0 if ctk.get_appearance_mode() == "Light" else 1
    
    # Get the hex colourcode
    hex_color = base_colors[index].lstrip("#")


    # Convert hex → RGB
    r, g, b = [int(hex_color[i:i+2], 16) for i in (0, 2, 4)]
    r, g, b = [x / 255.0 for x in (r, g, b)]

    # Convert to HSV (better for hue snapping)
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    # Snap hue to nearest primary
    if h < 1/6 or h > 5/6:   # red zone
        pure = (1.0, 0.0, 0.0)
    elif h < 0.5:            # green zone
        pure = (0.0, 1.0, 0.0)
    else:                    # blue zone
        pure = (0.0, 0.0, 1.0)

    # Apply brightness factor
    r, g, b = [min(1.0, max(0.0, x * factor)) for x in pure]

    # Back to hex
    return "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))




if __name__=="__main__":
    base_colors = ctk.ThemeManager.theme["CTkButton"]["fg_color"]  # list for light and dark mode color

    brighter_color = adjust_brightness(base_colors, 1.2)
    
    #my_button = ctk.CTkButton(root, text="Click", fg_color=brighter_color)