#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Nov 6 11:16:45 2026

@author: aidan-work
"""

import numpy as np
import sys
from is_outlier import is_outlier 
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.lines import Line2D

THIS_DIR = Path(__file__).resolve().parent

def Main_Sub_Data_Single_Panel_Plot(xmain_data, xmain_data_error, ymain_data,
                                    style_map, mainlabels, outlier=True,
                                    xlim=(0, 1), ylim=(0.05, 0.25),
                                    title_text=None, save_dir=None,
                                    file_name="default_1panel", b_w=False):
    
    ##Plots concatenated 1D arrays from all beams and files onto a single panel.
    
    xmainlabel, ymainlabel, colorbar_label = mainlabels

    x = np.asarray(xmain_data)
    xerr = np.asarray(xmain_data_error)
    y = np.asarray(ymain_data)

    if len(x) == 0:
        print(f"No data to plot for {file_name}.")
        return

    colors, hatches = zip(*style_map)
    colors = np.asarray(colors)
    hatches = np.asarray(hatches)

    # Filter outliers safely
    if outlier:
        mask = ~is_outlier(xerr, thresh=3)
        x = x[mask]
        xerr = xerr[mask]
        y = y[mask]
        colors = colors[mask]
        hatches = hatches[mask]

    fig, ax = plt.subplots(figsize=(8, 6))
    
    if not b_w:
        # Group by unique marker shape instead of calling scatter() once per point
        for marker in np.unique(hatches):
            m_mask = (hatches == marker)
            ax.scatter(x[m_mask], y[m_mask], c=colors[m_mask], marker=marker, s=20)
    else:
        ax.scatter(x, y, c='k', s=10)
        
   

    median_err = np.nanmedian(xerr)
    ax.axhline(y=median_err, color='k', linestyle='--', linewidth=2)
    ax.grid(True)

    if title_text is not None:
        ax.set_title(title_text, fontsize=12, loc='right')

    if xlim is not None:
        ax.set_xlim(*xlim)
    if ylim is not None:
        ax.set_ylim(*ylim)

    ax.set_xlabel(xmainlabel, fontsize=16)
    ax.set_ylabel(ymainlabel, fontsize=16)
    ax.tick_params(axis='both', labelsize=11)

    plt.tight_layout()

    out_dir = Path(save_dir) if save_dir is not None else THIS_DIR
    save_path = out_dir / f"{file_name}.png"
    plt.savefig(save_path, dpi=600)
    plt.close(fig)



def Main_Sub_Data_Four_Panel_Plot(xmain_data, xmain_data_error, ymain_data, 
                                  style_map, mainlabels, outlier=True,
                                  text_tuple_4 = None, file_name="default_4panel"):
    
    xmainlabel, ymainlabel, colorbar_label = mainlabels
    
    if text_tuple_4 != None:
        aspect_list = text_tuple_4[0]
        beam_length_list = text_tuple_4[1]
        beam_num_list = text_tuple_4[2]
    
    # Filter outliers element-wise safely
    if outlier:
        filtered_x, filtered_xerr, filtered_y, filtered_color, filtered_hatch = [], [], [], [], []
        for x, xerr, y, style in zip(xmain_data, xmain_data_error, ymain_data, style_map):
            x = np.array(x)
            xerr = np.array(xerr)
            y = np.array(y)
            
            color, hatch = zip(*style)
            color = np.array(color)
            hatch = np.array(hatch)
            
            mask = ~is_outlier(xerr, thresh=3)
            filtered_x.append(x[mask])
            filtered_xerr.append(xerr[mask])
            filtered_y.append(y[mask])
            filtered_color.append(color[mask])
            filtered_hatch.append(hatch[mask])
            
        xmain_data, xmain_data_error, ymain_data, colors, hatches = filtered_x, filtered_xerr, filtered_y, filtered_color, filtered_hatch
    
    # Calculate global max/min for shared Y-axis
    #Max_y = np.nanmax([np.nanmax(y) for y in ymain_data])
    #Min_y = np.nanmin([np.nanmin(y) for y in ymain_data])
    
    #Max_x = np.nanmax([np.nanmax(x) for x in xmain_data])
    #Min_x = np.nanmin([np.nanmin(x) for x in xmain_data])
    
    fig = plt.figure(figsize=(9, 8))
    plt.gcf().autofmt_xdate()  
        
    gs = fig.add_gridspec(2, 4, width_ratios=[47, 3, 47, 3], hspace=0.2, wspace=0.05, bottom=0.08, top=0.92)
    
    axes = []
    roman_numerals = ['i', 'ii', 'iii', 'iv']
    
    # Loop to generate 4 panels
    for i in range(4):
        row = i // 2                 # 0 for top row, 1 for bottom row
        col_data = (i % 2) * 2       # 0 for left column, 2 for right column
        #col_cbar = col_data + 1      # 1 for left cbars, 3 for right cbars
        
        
        
        
        ax = fig.add_subplot(gs[row, col_data])
        axes.append(ax)
        
        #error bar does not accept arrays or colors or markers 
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i]) #, c=colors[i], marker=hatches[i])
        xdata = xmain_data[i]
        ydata = ymain_data[i]
        color_map = colors[i]
        marker_map = hatches[i]
        
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i], ls = '', c = 'k') #, c=colors[i], marker=hatches[i])
        #c_invis = ax.scatter(xdata, ydata, c=color_map)
        #This is disgusting and inefficient, TEMPORARY
        #Scatter does not allow unique markers for every point 
        for point in range(len(xdata)):
            ax.scatter(xdata[point], ydata[point], c=color_map[point], marker=marker_map[point], s=20)
        
        
        x_std = np.nanmedian(xmain_data_error[i])
        ax.axhline(y=x_std, color='k', linestyle='--', linewidth=2)
        ax.grid(True)
        
        if text_tuple_4 != None:
            aspect_label = aspect_list[i]
            beam_length_label = beam_length_list[i]
            beam_num_label = beam_num_list[i]
            #ax.set_title(f'{roman_numerals[i]}) Beam {beam_num_label} \n Successful Betas: {beam_length_label} \n Aspect Angle: {aspect_label} ', fontsize=12, loc='right', y=0.8)
            ax.set_title(f'{roman_numerals[i]}) Successful Betas: {beam_length_label} \n Aspect Angle: {aspect_label} ', fontsize=12, loc='right', y=0.8)
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0.05, 0.25)
        
        # Hide y-ticks for the right column (panels ii and iv)
        if i % 2 != 0:
            ax.set_yticklabels([])
            
        
        
        ax.tick_params(axis='x', labelsize=10)
        
    # Super labels
    fig.supxlabel(xmainlabel, fontsize=18, x=0.50, y= 0.01)
    fig.supylabel(ymainlabel, fontsize=18, x=0.04, y=0.50)
    
    
    # Save & Show
    THIS_DIR = Path(__file__).resolve().parent
    save_path = THIS_DIR / f"{file_name}.png"
    plt.savefig(save_path, dpi=600)
    #plt.show()
    plt.close('all')
    
    return




def Main_Sub_Data_Eight_Panel_Plot(x_set1, xerr_set1, y_set1, 
                                   x_set2, xerr_set2, y_set2,
                                   stylish_map, mainlabels, outlier=True,
                                   text_tuple_8 = None, file_name="default_8panel"):
    
    xmainlabel1, xmainlabel2, ymainlabel, colorbar_label = mainlabels
    
    if text_tuple_8 != None:
        aspect_list = text_tuple_8[0]
        beam_length_list = text_tuple_8[1]
        beam_num_list = text_tuple_8[2]
        
        aspect_interleaved = [angle for angle in aspect_list for _ in (0, 1)]
        beam_length_interleaved = [length for length in beam_length_list for _ in (0, 1)]
        beam_num_interleaved = [num for num in beam_num_list for _ in (0, 1)]
        
    
    # Interleave the 2 datasets so they map perfectly to Left/Right columns in the loop
    xmain_data = [val for pair in zip(x_set1, x_set2) for val in pair]
    xmain_data_error = [val for pair in zip(xerr_set1, xerr_set2) for val in pair]
    ymain_data = [val for pair in zip(y_set1, y_set2) for val in pair]
    stylish_map_interleaved = [val for val in stylish_map for _ in (0, 1)]
    
    
    filtered_x, filtered_xerr, filtered_y, filtered_color, filtered_hatch = [], [], [], [], []
    for x, xerr, y, style in zip(xmain_data, xmain_data_error, ymain_data, stylish_map_interleaved):
        x = np.array(x)
        xerr = np.array(xerr)
        y = np.array(y)
        
        color, hatch = zip(*style)
        color = np.array(color)
        hatch = np.array(hatch)
        
        
        
        mask = ~is_outlier(xerr, thresh=3)
        filtered_x.append(x[mask])
        filtered_xerr.append(xerr[mask])
        filtered_y.append(y[mask])
        filtered_color.append(color[mask])
        filtered_hatch.append(hatch[mask])
        
    xmain_data, xmain_data_error, ymain_data, colors, hatches = filtered_x, filtered_xerr, filtered_y, filtered_color, filtered_hatch

    # Calculate global max/min for shared Y-axis
    Max_y = np.nanmax([np.nanmax(y) for y in ymain_data])
    Min_y = np.nanmin([np.nanmin(y) for y in ymain_data])

    #Max_x = np.nanmax([np.nanmax(x) for x in xmain_data])
    #Min_x = np.nanmin([np.nanmin(x) for x in xmain_data])
    
    fig = plt.figure(figsize=(12, 12))
    plt.gcf().autofmt_xdate()  
        
    gs = fig.add_gridspec(4, 4, width_ratios=[48, 2, 48, 2], hspace=0.3, wspace=0.08, bottom=0.05, top=0.92)
    
    axes = []
    roman_numerals = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii']
    
    for i in range(8):
        row = i // 2
        col_data = (i % 2) * 2       
        col_cbar = col_data + 1      
        
        ax = fig.add_subplot(gs[row, col_data])
        axes.append(ax)
        #ax.set_title(f'{roman_numerals[i]}) {subtitle_string}', fontsize=10, loc='left')
        
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i], c=cmap)
        
        #error bar does not accept arrays or colors or markers 
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i]) #, c=colors[i], marker=hatches[i])
        xdata = xmain_data[i]
        ydata = ymain_data[i]
        color_map = colors[i]
        marker_map = hatches[i]
        
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i], ls = '', c = 'k') #, c=colors[i], marker=hatches[i])
        #c_invis = ax.scatter(xdata, ydata, c=color_map)
        #This is disgusting and inefficient, TEMPORARY
        #Scatter does not allow unique markers for every point 
        for point in range(len(xdata)):
            ax.scatter(xdata[point], ydata[point], c=color_map[point], marker=marker_map[point], s=20)
        
        
        x_std = np.nanmedian(xmain_data_error[i])
        ax.axhline(y=x_std, color='k', linestyle='--', linewidth=2)
        ax.grid(True)
        
        if text_tuple_8 != None:
            aspect_label = aspect_interleaved[i]
            beam_length_label = beam_length_interleaved[i]
            beam_num_label = beam_num_interleaved[i]
            #ax.set_title(f'{roman_numerals[i]}) Beam {beam_num_label} \n Successful Betas: {beam_length_label} \n Aspect Angle: {aspect_label} ', fontsize=12, loc='right', y=0.8)
            ax.set_title(f'{roman_numerals[i]}) Successful Betas: {beam_length_label} \n Aspect Angle: {aspect_label} ', fontsize=12, loc='right', y=0.8)
        
        
        ax.set_ylim(0, 0.1)
        ax.set_xlim(0, 0.5)
        
        #if i % 2 != 0:
        #    ax.set_yticklabels([])
            
        if i < 6:
            ax.set_xticklabels([])
        else:
            if i == 6:
                ax.set_xlabel(xmainlabel1, fontsize=15)
                ax.tick_params(axis='x', labelsize=10)
            if i == 7:
                ax.set_xlabel(xmainlabel2, fontsize=15)
                ax.tick_params(axis='x', labelsize=10)

    fig.supylabel(ymainlabel, fontsize=18, x=0.04, y=0.50)
    
    THIS_DIR = Path(__file__).resolve().parent
    save_path = THIS_DIR / f"{file_name}.png"
    plt.savefig(save_path, dpi=600)
    plt.close('all')
    #plt.show()
    
    return 


def Main_Sub_Data_Six_Panel_Plot(x_set1, xerr_set1, y_set1, 
                                 x_set2, xerr_set2, y_set2, 
                                 x_set3, xerr_set3, y_set3,
                                 stylish_map, mainlabels, outlier=True,
                                 text_tuple=None, file_name="default_6panel"):
    
    xmainlabel, ymainlabel1, ymainlabel2, ymainlabel3, colorbar_label = mainlabels
    
    # Interleave the 3 datasets so they map perfectly to Col1/Col2/Col3 in the loop
    xmain_data = [val for triple in zip(x_set1, x_set2, x_set3) for val in triple]
    xmain_data_error = [val for triple in zip(xerr_set1, xerr_set2, xerr_set3) for val in triple]
    ymain_data = [val for triple in zip(y_set1, y_set2, y_set3) for val in triple]
    stylish_map_interleaved = [val for val in stylish_map for _ in range(3)]
    
    filtered_x, filtered_xerr, filtered_y, filtered_color, filtered_hatch = [], [], [], [], []
    for x, xerr, y, style in zip(xmain_data, xmain_data_error, ymain_data, stylish_map_interleaved):
        x = np.array(x)
        xerr = np.array(xerr)
        y = np.array(y)
        
        color, hatch = zip(*style)
        color = np.array(color)
        hatch = np.array(hatch)
        
        
        
        mask = ~is_outlier(xerr, thresh=3)
        filtered_x.append(x[mask])
        filtered_xerr.append(xerr[mask])
        filtered_y.append(y[mask])
        filtered_color.append(color[mask])
        filtered_hatch.append(hatch[mask])
        
    xmain_data, xmain_data_error, ymain_data, colors, hatches = filtered_x, filtered_xerr, filtered_y, filtered_color, filtered_hatch
    
    # Calculate global max/min for the shared x-axis
    #Not sharing y as units vary for some panels
    Max_x = np.nanmax([np.nanmax(x) for x in xmain_data])
    Min_x = np.nanmin([np.nanmin(x) for x in xmain_data])
    
    fig = plt.figure(figsize=(12, 8))
    plt.gcf().autofmt_xdate()  
        
    gs = fig.add_gridspec(2, 6, width_ratios=[32, 2, 32, 2, 32, 2], hspace=0.12, wspace=0.28, bottom=0.1, top=0.92)
    
    axes = []
    roman_numerals = ['i', 'ii', 'iii', 'iv', 'v', 'vi']
    
    for i in range(6):
        row = i // 3                 
        col_data = (i % 3) * 2       
        col_cbar = col_data + 1      
        
        ax = fig.add_subplot(gs[row, col_data])
        axes.append(ax)
        #ax.set_title(f'{roman_numerals[i]}) {subtitle_string}', fontsize=10, loc='left')
        
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i], c=cmap)
        
        #error bar does not accept arrays or colors or markers 
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i]) #, c=colors[i], marker=hatches[i])
        xdata = xmain_data[i]
        ydata = ymain_data[i]
        color_map = colors[i]
        marker_map = hatches[i]
        
        #c = ax.errorbar(xmain_data[i], ymain_data[i], xerr=xmain_data_error[i], ls = '', c = 'k') #, c=colors[i], marker=hatches[i])
        #c_invis = ax.scatter(xdata, ydata, c=color_map)
        #This is disgusting and inefficient, TEMPORARY
        #Scatter does not allow unique markers for every point 
        for point in range(len(xdata)):
            ax.scatter(xdata[point], ydata[point], c=color_map[point], marker=marker_map[point], s=20)
        
        
        x_std = np.nanmedian(xmain_data_error[i])
        ax.axhline(y=x_std, color='k', linestyle='--', linewidth=2)
        ax.grid(True)
        #cax = fig.add_subplot(gs[row, col_cbar])
        #cbar = fig.colorbar(c_invis, cax=cax)
        #cbar.ax.tick_params(labelsize=10)
        #cbar.set_label(fontsize=14, label=colorbar_label)
        
        #ax.set_ylim(Min_y*0.9, Max_y*1.1)
        #ax.set_xlim(0, Max_x*1.1)
        
        ax.set_ylim(0, 0.6)
        ax.set_xlim(0, 1)
        
        if (i % 3) != 0:
            if i == 1:
                ax.set_ylabel(ymainlabel2, fontsize=10, x=0.04, y=0.01)
            elif i ==2:
                ax.set_ylabel(ymainlabel3, fontsize=10, x=0.04, y=0.01)    
           
        else:
            #ax.set_yticklabels([])
            
            if i == 0:
                ax.set_ylabel(ymainlabel1, fontsize=10, x=0.04, y=0.01) 
            
                
        if i < 3:
            ax.set_xticklabels([])

    #fig.supylabel(ymainlabel1, fontsize=12, x=0.04, y=0.50)
    
    fig.supxlabel(xmainlabel, fontsize=18, x=0.50, y=0.03)
    ax.tick_params(axis='x', labelsize=10)
    THIS_DIR = Path(__file__).resolve().parent
    save_path = THIS_DIR / f"{file_name}.png"
    plt.savefig(save_path, dpi=600)
    #plt.show()
    
    plt.close('all')
    return



def build_aspect_legend_handles(style_fn, angle_range=(0.0, 90.0),
                                step=0.1, active_styles=None):
    """
    Probes style_fn (expecting radians) across angle_range (in degrees) to find
    each contiguous (color, marker) window and return Line2D legend handles.
    """
    lo_deg, hi_deg = angle_range
    grid_deg = np.arange(lo_deg, hi_deg + step / 2, step)
    raw_styles = style_fn(np.deg2rad(grid_deg))

    # Normalize colors to hex so string, tuple, and RGB(A) arrays match reliably
    norm_styles = [
        (mcolors.to_hex(c, keep_alpha=True), m) if (c is not None and m is not None) else None
        for c, m in raw_styles
    ]

    windows = []
    start_deg = None
    curr_style = None

    for deg, st in zip(grid_deg, norm_styles):
        if st != curr_style:
            if curr_style is not None:
                windows.append((start_deg, deg, curr_style))
            start_deg = deg
            curr_style = st
    if curr_style is not None:
        windows.append((start_deg, grid_deg[-1], curr_style))

    # Keep only windows that actually appear in the plotted data
    if active_styles is not None:
        active_set = {
            (mcolors.to_hex(c, keep_alpha=True), m)
            for c, m in active_styles
            if c is not None and m is not None
        }
        windows = [w for w in windows if w[2] in active_set]

    handles = []
    for w_lo, w_hi, (color_hex, marker) in windows:
        label = f"{round(float(w_lo), 1):g}°–{round(float(w_hi), 1):g}°"
        handles.append(
            Line2D(
                [0], [0],
                marker=marker,
                color='none',
                markerfacecolor=color_hex,
                markeredgecolor=color_hex,
                markersize=7,
                label=label,
            )
        )
    return handles


"""
Color by beam (using aspect angle mapping function)
Grab nanmedian, stddev, and errors from every graph set per beam graphed to print for table 

Overview of event Some other beam of interest vs Vertical beam zoomed to event 2 side by side  each 4 panel electron, ion temp, plasma density, los velocity) RTI
(total 8 panel)

1x - 3x event = 3 figuress 

Simple intro figure 1
- Beta Ratio 4~ beams vs Mag Latitude
Fig 2
Repeat of Fig 1 isolating Beta perp / par vs lat, 8 box to compare 4 beam 
Fig 3
- Beta vs Error compare to Beta vs 95th percenttile error, zoom to 2 beams? also compare residuals vs fit, 
6 pane plot
Fig 4
? 

3x Figure 3x Event = 9 Figures 





GRAPH 1- Beta Ratio (with Error) max 4 beams vs Mag Latitude
    - Beta vs Error also an option 
    - Residuals from fit compared to error also an option 
    - Expand confidence tails --> use 95th percentile error t tails distribution 
GRAPH 2- Beta Perp (with Error) vs Mag Latitude
Graph 3- Beta Parallel (with Ratio) vs Mag Latitude 
Graph 4- Schunk and Nagy Sum check / geometry check (probably worth doing vs weighted sum of error)


"""
