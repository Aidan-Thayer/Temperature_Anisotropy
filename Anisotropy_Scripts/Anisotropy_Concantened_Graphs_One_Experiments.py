#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Dec 6 20:47:58 2026

@author: aidan-work
"""

import numpy as np
import pickle
import os
from pathlib import Path

from file_picker import file_picker_gui
from Beam_ColorMap import Window_Style_Wrapper
from Beta_Output_Graphs import Main_Sub_Data_Single_Panel_Plot

# Get the absolute path to the directory containing the current script
THIS_DIR = Path(__file__).resolve().parent

# Flag for mode choices: SSEBIT, World Day, Imaginglp, Topside56, or Hot
Flag = 'Hot'

# CUSTOMIZE THE PATH TO THE DATAFILE RELATIVE TO YOUR SYSTEM
General_Data_Path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/Data_Files/'

if Flag == 'Imaginglp':
    path = General_Data_Path + "Imaging_lp/"
elif Flag == 'World Day':
    path = General_Data_Path + "World_Day/"
elif Flag == 'SSEBIT':
    path = General_Data_Path + 'SSEBIT/'
elif Flag == 'Topside56':
    path = General_Data_Path + 'Topside56/'
elif Flag == 'Hot':
    path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/Anisotropy_Project/High_Temp/Confirmed_Event_Files/'

Correlation_Cutoff_Array = [0.5]  # e.g., [0.3, 0.5, 0.7]

filename = file_picker_gui('pickle', 'pkl', path_format=False, path = path)
filename_str = str(filename)
#filename2 = '20140911.001_lp_1min-fitcal-vvelsLat-60sec.h5'

period_sep = filename.find('.') + 4
file_start = filename.find('2')

#Assuming standard naming convention 
#This grabs just the full date + the right number experiment for that day
#Experiment number is 3 digit numeral, need to go 1 past for indexing  
short_filename = filename[file_start:period_sep]
folder_path = path + short_filename

# Optional: set to a string like 'Neutral Speed' to restrict to specific files, or None for all
filename_filter = None

if not os.path.exists(path):
    raise FileNotFoundError(f"Error: Directory does not exist: {path}")

for Correlation_Cutoff in Correlation_Cutoff_Array:
    folder_path = os.path.join(path, f"Combined_Correlation_{Correlation_Cutoff}")
    os.makedirs(folder_path, exist_ok=True)

    # Accumulate beam chunks in lists, then concatenate once at the end to minimize memory copies
    chunks = {
        'ordered_beta': [],
        'beta_error': [],
        'beta_parallel': [],
        'beta_parallel_error': [],
        'beta_perp': [],
        'beta_perp_error': [],
        'beta_error_95th': [],
        'beta_res': [],
        'aspect1': [],
    }
    all_styles = []
    files_loaded = 0

    for pickle_filename in sorted(os.listdir(path)):
        if not (pickle_filename.endswith('.pkl') and str(Correlation_Cutoff) in pickle_filename and str(short_filename) in pickle_filename):
            continue
        if filename_filter is not None and filename_filter not in pickle_filename:
            continue

        pickle_file = os.path.join(path, pickle_filename)

        with open(pickle_file, 'rb') as f:
            (Other_Beam_List, Beta_Beam_List, Ordered_Beta_List, Mag_Latitude1_List,
             Altitude1_List, Aspect1_List, Aspect2_List, Correlation_List,
             Beta_Parallel_List, Beta_Perp_List, Beta_Parallel_Error_List,
             Beta_Perp_Error_List, Beta_Error_List, Beta_Ratio_List,
             Beta_Compare_List, Beta_Error_95th_List, Beta_Parallel_Error_95th_List,
             Beta_Perp_Error_95th_List, Beta_Res_List, Beta_Parallel_Res_List,
             Beta_Perp_Res_List, short_ut, short_ut2,
             Elevation_Ang_Array, Azimuth_Ang_Array) = pickle.load(f)

        # Iterate through every beam in the ragged list of lists and skip empty beams
        for b in range(len(Ordered_Beta_List)):
            if len(Ordered_Beta_List[b]) == 0:
                continue

            chunks['ordered_beta'].append(np.asarray(Ordered_Beta_List[b]))
            chunks['beta_error'].append(np.asarray(Beta_Error_List[b]))
            chunks['beta_parallel'].append(np.asarray(Beta_Parallel_List[b]))
            chunks['beta_parallel_error'].append(np.asarray(Beta_Parallel_Error_List[b]))
            chunks['beta_perp'].append(np.asarray(Beta_Perp_List[b]))
            chunks['beta_perp_error'].append(np.asarray(Beta_Perp_Error_List[b]))
            chunks['beta_error_95th'].append(np.asarray(Beta_Error_95th_List[b]))
            chunks['beta_res'].append(np.asarray(Beta_Res_List[b]))
            chunks['aspect1'].append(np.asarray(Aspect1_List[b]))

            # Preserve per-beam style mapping and extend into one flat list of (color, marker) tuples
            style = Window_Style_Wrapper(Aspect2_List[b], 18, 3, rad=True)
            all_styles.extend(style)

        files_loaded += 1

    if files_loaded == 0 or len(chunks['ordered_beta']) == 0:
        print(f"No valid data found for Correlation Cutoff {Correlation_Cutoff} in {path}")
        continue

    # Flatten all beams from all matching files into contiguous 1D NumPy arrays
    all_ordered_beta = np.concatenate(chunks['ordered_beta'])
    all_beta_error = np.concatenate(chunks['beta_error'])
    all_beta_parallel = np.concatenate(chunks['beta_parallel'])
    all_beta_parallel_error = np.concatenate(chunks['beta_parallel_error'])
    all_beta_perp = np.concatenate(chunks['beta_perp'])
    all_beta_perp_error = np.concatenate(chunks['beta_perp_error'])
    all_beta_error_95th = np.concatenate(chunks['beta_error_95th'])
    all_beta_res = np.concatenate(chunks['beta_res'])
    all_aspect1 = np.concatenate(chunks['aspect1'])

    median_aspect_deg = round(np.nanmedian(all_aspect1) * 180 / np.pi, 2)
    total_points = len(all_ordered_beta)
    
    spect_style_fn = lambda rad_vals: Window_Style_Wrapper(rad_vals, 18, 3, rad=True)

    title_summary = (
        f"{short_filename} | Total Betas: {total_points}\n"
        f"Correlation: {Correlation_Cutoff}"
    )

    # 1. Combined Beta Ratio vs. Beta Ratio Error
    Main_Sub_Data_Single_Panel_Plot(
        all_ordered_beta, all_beta_error, all_beta_error,
        all_styles,
        mainlabels=('Beta Ratio', 'Beta Ratio Error', 'Aspect Angle [deg]'),
        xlim=(0, 1), ylim=(0.05, 0.25),
        title_text=title_summary,
        save_dir=folder_path,
        file_name=f"{Correlation_Cutoff} Combined Beta Basic {short_filename}"
    )

    # 2. Combined Beta Parallel vs. Error
    Main_Sub_Data_Single_Panel_Plot(
        all_beta_parallel, all_beta_parallel_error, all_beta_parallel_error,
        all_styles,
        mainlabels=('Beta Parallel', 'Individual Beta Error', 'Aspect Angle [deg]'),
        xlim=(0, 0.5), ylim=(0, 0.1),
        title_text=title_summary,
        save_dir=folder_path,
        file_name=f"{Correlation_Cutoff} Combined Beta Parallel {short_filename}"
    )

    # 3. Combined Beta Perpendicular vs. Error
    Main_Sub_Data_Single_Panel_Plot(
        all_beta_perp, all_beta_perp_error, all_beta_perp_error,
        all_styles,
        mainlabels=('Beta Perpendicular', 'Individual Beta Error', 'Aspect Angle [deg]'),
        xlim=(0, 0.5), ylim=(0, 0.1),
        title_text=title_summary,
        save_dir=folder_path,
        file_name=f"{Correlation_Cutoff} Combined Beta Perp {short_filename}"
    )

    # 4. Combined Beta Ratio vs. 95th Percentile Error
    Main_Sub_Data_Single_Panel_Plot(
        all_ordered_beta, all_beta_error_95th, all_beta_error_95th,
        all_styles,
        mainlabels=('Beta Ratio', '95th Percentile Error', 'Aspect Angle [deg]'),
        xlim=(0, 1), ylim=(0, 0.6),
        title_text=title_summary,
        save_dir=folder_path,
        file_name=f"{Correlation_Cutoff} Combined Beta 95th Error {short_filename}"
    )

    # 5. Combined Beta Ratio vs. Residuals
    Main_Sub_Data_Single_Panel_Plot(
        all_ordered_beta, all_beta_error, all_beta_res,
        all_styles,
        mainlabels=('Beta Ratio', 'Residuals', 'Aspect Angle [deg]'),
        xlim=(0, 1), ylim=(0, 0.6),
        title_text=title_summary,
        save_dir=folder_path,
        file_name=f"{Correlation_Cutoff} Combined Beta Residuals {short_filename}"
    )

    print(f"Finished Correlation {Correlation_Cutoff}: combined {files_loaded} files ({total_points} points).")

print('Done')