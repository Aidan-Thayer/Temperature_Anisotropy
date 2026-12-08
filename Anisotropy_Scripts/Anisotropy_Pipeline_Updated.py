#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
An example using Anisotropy_Core_Functions.py to find a window of a given RISR-N file
then use that window to find betas 
It also shows an example of included helper file finder GUI (all credit tkinter)

@author: Aidan Thayer- NJIT
"""

#Required functional packages
import os 
import glob 
from Anisotropy_Core_Functions import Optimal_Window_Finder, Beta_Finder
#Helper functions used for file import ease
from file_picker import file_picker_gui, filename_extractor_loop
from AMISR_Files import Open_AMISR, Open_AMISR_vvels

import datetime

#Set these filepaths for your own system 
#This is how I have sorted my RISR-N Files, feel free to use your own system 
# This assumes the velocity path and temperature measurement path are different!!
#'Anisotropy_Project/High_Temp/Confirmed_Event_Files'
General_Data_Path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/'
path = General_Data_Path + 'Anisotropy_Project/High_Temp/Confirmed_Event_Files/'
velocity_path = General_Data_Path + "Data_Files/Velocities/"


#Can Lower Correlation from 0.7 to try and get more data 
Correlation_Cutoff_Array = [0.5] 
#Error flag removes points where error is greater than the value
#More agressive inherently for large beam experiments 
error_flag = True
#Input a small constant neutral wind speed to check effect of 
#neutral velocity on answer. Keep this less than order of ion velocity 
Neutral_speed = 0

#file_picker_gui('h5', 'h5', path_format = False, path = Actual_Data_Path)    
filename = file_picker_gui('h5', 'h5', path_format=False, path = path)
#filename = str(filepath)

period_sep = filename.find('.') + 4
file_start = filename.find('2')

#Assuming standard SRI file naming convention 
#This grabs just the full date + the right number experiment for that day
#Experiment number is 3 digit numeral, need to go 1 past for indexing  
short_filename = filename[file_start:period_sep]
folder_path = path + short_filename

#Automatch relevant velocity file with glob
# Construct the pattern for glob
pattern = os.path.join(velocity_path, "{}*h5".format(short_filename))
# Find vvels file matching the experiment name
filename2 = glob.glob(pattern)[0]


#Hot 20170622.001 at 0.5 Starting 2017-06-22 15:45:37 Ending 2017-06-22 17:46:37 Correlated Betas.pkl
#Hot 20180814.001 at 0.5 Starting 2018-08-18 17:01:36 Ending 2018-08-18 19:00:36 Correlated Betas.pkl
#Hot 20180531.001 at 0.5 Starting 2018-06-02 17:30:49 Ending 2018-06-02 19:29:49 Correlated Betas.pkl
#Hot 20160630.003 at 0.5 Starting 2016-06-30 17:31:22 Ending 2016-06-30 19:31:22 Correlated Betas
start = '2017-06-22 15:44:00'
end = '2017-06-22 17:50:00'
format_string = '%Y-%m-%d %H:%M:%S'

start_date = datetime.datetime.strptime(start, '%Y-%m-%d %H:%M:%S')
end_date = datetime.datetime.strptime(end, '%Y-%m-%d %H:%M:%S')
time_limits = (start_date, end_date)



Beta_Finder(filename, filename2, time_limits)
