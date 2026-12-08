#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 01:04:34 2026

@author: aidan-work
"""
#import marppy as mp
import os
import glob 
#Used for file import ease
from file_picker import filename_extractor_loop
from Anisotropy_Core_Functions import Beta_Finder, Optimal_Window_Finder
import re
#from Beam_ColorMap import Beam_Style, get_style_by_angle


General_Data_Path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/'
path = General_Data_Path + 'Anisotropy_Project/High_Temp/Confirmed_Event_Files/'
velocity_path = General_Data_Path + "Data_Files/Velocities/"

filename_list = filename_extractor_loop(path, extra_logic='h5', print_option = False)

for filename in filename_list:
    
    period_sep = filename.find('.') + 4
    file_start = filename.find('2')
    
    #Assuming standard SRI file naming convention 
    #This grabs just the full date + the right number experiment for that day
    #Experiment number is 3 digit numeral, need to go 1 past for indexing  
    short_filename = filename[file_start:period_sep]
    folder_path = path + short_filename

    #Automatch relevant velocity file with glob
    # Construct the pattern for glob
    
    try:
        vel_pattern = os.path.join(velocity_path, "{}*h5".format(short_filename))
        # Find vvels file matching the experiment name
        filename2 = glob.glob(vel_pattern)[0]
        
        #pkl_pattern = os.path.join(path, "Hot {} at 0.5 *pkl".format(short_filename))
        #pkl_filename = glob.glob(pkl_pattern)[0]
        
        lowerlim, upperlim, beta_array = Optimal_Window_Finder(filename, True, 120, 15)
        
        time_limits = (lowerlim, upperlim)
        
        Beta_Finder(filename, filename2, time_limits)
        
        
    except:
        break 
    
    
    #Fix later so works in 2020's
    #year = 'ing'
    #date_positions = [match.start for match in re.finditer(year, pkl_filename)]
    
    #print(date_positions)
    
    #Beta_Finder(filename, filename2, time_limits)
    

    #
    
    
    
    