#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Monday Oct 5 11:26:19 2026

@author: aidan-work

#Trying to keep spatially consistent beam color maps across anisotropy project
"""

import itertools
from math import pi

# Universal Okabe-Ito Colorblind Hex Codes
okabe_ito = ["#E69F00", "#56B4E9", "#009E73", "#0072B2", "#D55E00", "#CC79A7"]
#Use line_styles if you need to do lines instead of scatter plots
hatches = [".", ">", "x", "<", "+", "*"]
line_styles = ["--", "-.", ":", "-"]



#Build deterministic sector styles (15-degree direction bins)
def Beam_Style(angle_deg, num_sectors, min_lon=0, max_lon= 360):
    """
    Returns the exact same color and hatch for any given direction (0-360°),
    guaranteeing consistency across different datasets.
    """
    
    NUM_SECTORS = 14
    SECTOR_STYLES = [
        {"color": c, "hatch": h} 
        for h, c in itertools.product(hatches, okabe_ito)  # 2 hatches x 7 colors = 14 styles
    ]
    
    
    sector_size = max_lon - min_lon
    # Normalize angle to sector size
    norm_angle = angle_deg % sector_size
    
    
    # Calculate sector index (sector_size / number styles (14 above) = x° per sector)
    # Allowing sector size as a variable means you can normalize this for varying groups
    sector_size = sector_size / NUM_SECTORS
    sector_idx = int(norm_angle // sector_size) % NUM_SECTORS
    
    return SECTOR_STYLES[sector_idx]


def Beam_Style_Wrapper(angle_array, min_lon_wrap = 0, max_lon_wrap=180):
    
    style_dict_list = []
    for angle in angle_array:
        
        style_dict = Beam_Style(angle, min_lon_wrap, max_lon_wrap)
        style_dict_list.append(style_dict)
        
    return style_dict_list 


def Window_Style_Wrapper(angle_array, color_step_wrap = 16, hatch_step_wrap=3, rad=False):
    
    style_tuple_list = []
    for angle in angle_array:
        
        if rad==True:
            angle*=180/pi
        
        style_tuple = get_style_by_angle(angle, color_step_wrap, hatch_step_wrap)
        style_tuple_list.append(style_tuple)
        
    return style_tuple_list 




#Attempt 2 
def get_style_by_angle(lon, color_step=6, hatch_step=1):
    """
    Absolute global binning:
     WARNING: (ONLY WORKS WITH SMALL ANGLE WINDOW)   
    - Color changes every color_step degrees of Longitude.
    - Hatch changes every hatch_step degree within that window.
    """
    # Color Index: Integer division by color step (cycled across palette length)
    major_idx = int(lon // color_step)
    color = okabe_ito[major_idx % len(okabe_ito)]
    
    # Hatch Index: Step through hatche options inside the current window
    lon_in_window = lon % color_step
    minor_idx = int(lon_in_window // hatch_step)
    minor_idx = min(minor_idx, len(hatches) - 1)  # Boundary guard
    hatch = hatches[minor_idx]
    
    return color, hatch

