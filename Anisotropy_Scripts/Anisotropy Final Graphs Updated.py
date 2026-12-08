#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon May  5 14:44:53 2025

@author: aidan
"""
import numpy as np
import math
import sys
import pickle
import os 
from pathlib import Path
#Used for file import ease

from file_picker import file_picker_gui
from Beam_ColorMap import get_style_by_angle, Window_Style_Wrapper
from Beta_Output_Graphs import Main_Sub_Data_Four_Panel_Plot, Main_Sub_Data_Six_Panel_Plot, Main_Sub_Data_Eight_Panel_Plot


#For graphing on the way 
##import Companion_Temperature_Perpendicular_Graphs

#or do it yourself
#import matplotlib.pyplot as plt
#from matplotlib.colors import LinearSegmentedColormap
#from matplotlib.colors import ListedColormap
#from matplotlib.dates import DateFormatter
#import matplotlib.dates as mdates #import date2num 
#import statsmodels.api as sm

#from matplotlib.colors import Normalize 
#import matplotlib.cm as cm
#import plotly.express as px


# Get the absolute path to the directory containing the current script
THIS_DIR = Path(__file__).resolve().parent


# CUSTOMIZE THE ALTITUDE SCALE (I RECOMMEND KEEPING BETWEEN 200 KM AND 400 KM)
alt_lowerlim = 200
alt_upperlim = 400


#Flag for mode choices are SSEBIT, World Day, or Imaginglp
Flag = 'Hot'

# CUSTOMIZE THE ION TEMPERATURE SCALE [K] 
# (POINTS WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
ti_upperlim = 4000
ti_lowerlim = 200

# CUSTOMIZE THE PLASMA/ELECTRON DENSITY SCALE [m-3 IN LOG SCALE!] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
nel_upperlim = 12 #10e10
nel_lowerlim = 10 #10e9

# CUSTOMIZE THE LINE-OF-SIGHT ION VELOCITY SCALE [m/s] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE KEPT SO DIFFUSION PROCESSES ARE VISIBLE)
losv_upperlim = 500
losv_lowerlim = -500

# CUSTOMIZE THE ELECTRON TEMPERATURE SCALE [K] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
te_upperlim = 3000
te_lowerlim = 500


##Velocity limits 

# North-South
vin_upperlim = 2000
vin_lowerlim = -3500

# East-West
vie_upperlim = 1000
vie_lowerlim = -2500

#Set color scale for graphing
colorscale = 'viridis'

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



Correlation_Cutoff_Array = [0.5] #[0.3, 0.5, 0.7]
#Neutral_Label = ''
neutral_filename = ''

for Correlation_Cutoff in Correlation_Cutoff_Array:
    folder_path = path + short_filename  + '/Correlation ' + str(Correlation_Cutoff)

    #sys.exit('Break')

    if not os.path.exists(folder_path):
      os.makedirs(folder_path)
      print(f"Folder '{folder_path}' created.")
    else:
      print(f"Folder '{folder_path}' already exists.")
    



    
    #This should be the format
    #I should probably define some stuff with time_lowerlim and time_upperlim to screen 
    #for files better, this is a to do later problem  
    #pickle_file = '{} {} {} {} at {} Starting {} Ending {} Correlated Betas.pkl'.format(path, Flag, filename, Flag, Correlation_Cutoff, time_lowerlim, time_upperlim)
    
    
    
    #This will auto run through every neutral wind variation that the pickle file has  
    #Probably not necessary with tkinter selection 
    #Thinking of making two paths- one you select the h5 file and it runs every pickle file related to that event, the other you select the pickle and 
    #it just runs that one file, this is basically the former at the this point
    if not os.path.exists(path):
        print('Error: File Does not exist')
    else:
        
        #df = pd.read_csv(csv_f)
        
        for pickle_filename in os.listdir(path):
            
            
            
            
            
            
            
            if pickle_filename.endswith('.pkl') and short_filename in pickle_filename and str(Correlation_Cutoff) in pickle_filename:
                pickle_file = os.path.join(path, pickle_filename)
                
                #print(pickle_file)
                
                with open(pickle_file, 'rb') as f:
                    
                    
                    [Other_Beam_List, Beta_Beam_List, Ordered_Beta_List, Mag_Latitude1_List, Altitude1_List, Aspect1_List, Aspect2_List, Correlation_List, Beta_Parallel_List,
                                            Beta_Perp_List, Beta_Parallel_Error_List, Beta_Perp_Error_List, Beta_Error_List, Beta_Ratio_List, 
                                            Beta_Compare_List, Beta_Error_95th_List, Beta_Parallel_Error_95th_List, Beta_Perp_Error_95th_List, 
                                            Beta_Res_List, Beta_Parallel_Res_List, Beta_Perp_Res_List, short_ut, short_ut2, 
                                            Elevation_Ang_Array, Azimuth_Ang_Array] = pickle.load(f)
                    
                    
                    
                    #Other_Beam_List, Beta_Beam_List, Ordered_Beta_List, Mag_Latitude1_List, Altitude1_List, Aspect1_List, Correlation_List, Beta_Parallel_List,
                     #                       Beta_Perp_List, Beta_Parallel_Error_List, Beta_Perp_Error_List, Beta_Error_List, Beta_Ratio_List, 
                      #                      Beta_Compare_List, Beta_Error_95th_List, Beta_Parallel_Error_95th_List, Beta_Perp_Error_95th_List, 
                       #                     Beta_Res_List, Beta_Parallel_Res_List, Beta_Perp_Res_List, ut, ut2, Elevation_Ang_Array, Azimuth_Ang_Array
                    
                    
                    if 'Neutral Speed' in pickle_filename:
                        #Get end of substring not beginning
                        Neutral_index = pickle_file.index('Neutral Speed ') + len('Neutral Speed ')
                        Neutral_Speed = pickle_file[Neutral_index:Neutral_index+4]
                        Neutral_Label = 'Neutral Speed {}'.format(Neutral_Speed)
                        neutral_filename = Neutral_Label
                    else:
                        neutral_filename = ''
                    
                    
                    time_lowerlim = short_ut[0]
                    time_upperlim = short_ut[-1]
                    
                    
                    
                    sizes = []
                    
                    beam_tracker = 1
                    beam_with_data = 1
                    
                    sorted_indices = sorted(range(len(Other_Beam_List)), key=lambda i: len(Other_Beam_List[i]), reverse=True)
                    
                    #key = lambda x: b.index(x)).
                    #key = lambda x: Sorted_Other_Beam_List.index(x)
                    
                    Sorted_Other_Beam_List = [Other_Beam_List[i] for i in sorted_indices]
                    Sorted_Beta_Beam_List = [Beta_Beam_List[i] for i in sorted_indices]
                    Sorted_Ordered_Beta_List = [Ordered_Beta_List[i] for i in sorted_indices]
                    Sorted_Mag_Latitude1_List = [Mag_Latitude1_List[i] for i in sorted_indices]
                    Sorted_Altitude1_List = [Altitude1_List[i] for i in sorted_indices]
                    Sorted_Aspect1_List = [Aspect1_List[i] for i in sorted_indices]
                    Sorted_Aspect2_List = [Aspect2_List[i] for i in sorted_indices]
                    #Sorted_Elevation_List = [Elevation_Ang_Array[i] for i in sorted_indices]
                    #Sorted_Azimuth_List = [Azimuth_Ang_Array[i] for i in sorted_indices]
                    
                    
                    Sorted_Correlation_List = [Correlation_List[i] for i in sorted_indices]
                    Sorted_Beta_Parallel_List = [Beta_Parallel_List[i] for i in sorted_indices]
                    Sorted_Beta_Perp_List = [Beta_Perp_List[i] for i in sorted_indices]
                    Sorted_Beta_Parallel_Error_List = [Beta_Parallel_Error_List[i] for i in sorted_indices]
                    Sorted_Beta_Perp_Error_List = [Beta_Perp_Error_List[i] for i in sorted_indices]
                    Sorted_Beta_Error_List = [Beta_Error_List[i] for i in sorted_indices]
                    Sorted_Beta_Ratio_List = [Beta_Ratio_List[i] for i in sorted_indices]
                    Sorted_Beta_Compare_List = [Beta_Compare_List[i] for i in sorted_indices]
                    
                    
                    Sorted_Beta_Error_95th_List = [Beta_Error_95th_List[i] for i in sorted_indices]
                    Sorted_Beta_Parallel_Error_95th_List = [Beta_Parallel_Error_95th_List[i] for i in sorted_indices]
                    Sorted_Beta_Perp_Error_95th_List = [Beta_Perp_Error_95th_List[i] for i in sorted_indices]
                    
                    Sorted_Beta_Res_List = [Beta_Res_List[i] for i in sorted_indices]
                    Sorted_Beta_Parallel_Res_List = [Beta_Parallel_Res_List[i] for i in sorted_indices]
                    Sorted_Beta_Perp_Res_List = [Beta_Perp_Res_List[i] for i in sorted_indices]
                        
                    
                    samples = len(Sorted_Other_Beam_List) - 1
                    if samples <= 3:
                        print('Not enough samples to plot file')
                        #sys.exit('Not enough samples to plot file')
                        continue
                        
                    #Change 4 to length 
                    Length = 4
                    Sorted_Other_Beam_Array = Sorted_Other_Beam_List[:Length]
                    Sorted_Beta_Beam_Array = Sorted_Beta_Beam_List[:Length]
                    Sorted_Ordered_Beta_Array = Sorted_Ordered_Beta_List[:Length]
                    Sorted_Mag_Lat_Array = Sorted_Mag_Latitude1_List[:Length]
                    Sorted_Altitude_Array = Sorted_Altitude1_List[:Length]
                    Sorted_Correlation_Array = Sorted_Correlation_List[:Length]
                    Sorted_Beta_Parallel_Array = Sorted_Beta_Parallel_List[:Length]
                    Sorted_Beta_Perp_Array = Sorted_Beta_Perp_List[:Length]
                    Sorted_Beta_Parallel_Error_Array = Sorted_Beta_Parallel_Error_List[:Length]
                    Sorted_Beta_Perp_Error_Array = Sorted_Beta_Perp_Error_List[:Length]
                    Sorted_Beta_Error_Array = Sorted_Beta_Error_List[:Length]
                    Sorted_Beta_Ratio_Array = Sorted_Beta_Ratio_List[:Length]
                    Sorted_Beta_Compare_Array = Sorted_Beta_Compare_List[:Length]
                    Sorted_Beta_Error_95th_Array = Sorted_Beta_Error_95th_List[:Length]
                    Sorted_Beta_Parallel_Error_95th_Array = Sorted_Beta_Parallel_Error_95th_List[:Length]
                    Sorted_Beta_Perp_Error_95th_Array = Sorted_Beta_Perp_Error_95th_List[:Length]
                    Sorted_Beta_Res_Array = Sorted_Beta_Res_List[:Length]
                    Sorted_Beta_Parallel_Res_Array = Sorted_Beta_Parallel_Res_List[:Length]
                    Sorted_Beta_Perp_Res_Array = Sorted_Beta_Perp_Res_List[:Length]
                    #Sorted_Elevation_Angle_Array = Sorted_Elevation_List
                    #Sorted_Azimuth_Angle_Array = Sorted_Azimuth_List
                    Sorted_Aspect1_Array = Sorted_Aspect1_List[:Length]
                    Sorted_Aspect2_Array = Sorted_Aspect2_List[:Length]
                    
                    
                    # The x and y here are actually swapped
                    xrange = math.ceil(samples/3)
                    yrange = 3
                    
                    
                    Style_List = []
                    
                    for Aspect in Sorted_Aspect2_Array:
                        style = Window_Style_Wrapper(Aspect, 18, 3, rad=True)
                        Style_List.append(style)
                    
                    
                    
                    aspect_list = [round(np.nanmedian(aspect) * 180/np.pi, 2) for aspect in Sorted_Aspect1_Array[0:Length]]
                    beta_num_list = [len(beta) for beta in Sorted_Ordered_Beta_Array]
                    beam_num = [beam[0] for beam in Sorted_Beta_Beam_Array]
                    
                    #print(len(Sorted_Beta_Parallel_Array[0]))
                    #print(len(Sorted_Beta_Perp_Array[0]))
                    
                    
                    #sys.exit('check')
                    Four_Panel_Labels = 'Beta Ratio', 'Beta Ratio Error', 'Aspect Angle [deg]'
                    Eight_Panel_Labels = 'Beta Parallel', 'Beta Perpendicular', 'Individial Beta Error', 'Aspect Angle [deg]'
                    Six_Panel_Labels = 'Beta Ratio', 'Beta Ratio Error', '95th Percentile Error', 'Residuals', 'temp'
                    
                    
                    Beam_Tuple = (aspect_list, beta_num_list, beam_num)
                    
                    
                    #sys.exit('check')
                    
                    #Beta vs Error compare to Beta vs 95th percenttile error, zoom to 2 beams? also compare residuals vs fit, 
                    #6 pane plot
                    #xmainlabel1, xmainlabel2, xmainlabel3, ymainlabel1, ymainlabel2, ymainlabel3, colorbar_label 
                    
                    Beta_Ratio_Graph = Main_Sub_Data_Four_Panel_Plot(Sorted_Ordered_Beta_Array, Sorted_Beta_Error_Array, Sorted_Beta_Error_Array, 
                                                                     Style_List, Four_Panel_Labels, text_tuple_4=Beam_Tuple, file_name=f"{Correlation_Cutoff} {neutral_filename} {short_filename} Beta Basic")
                    
                    
                    
                    Beta_Par_Perp_Graph = Main_Sub_Data_Eight_Panel_Plot(Sorted_Beta_Parallel_Array, Sorted_Beta_Parallel_Error_Array, Sorted_Beta_Parallel_Error_Array, Sorted_Beta_Perp_Array, Sorted_Beta_Perp_Error_Array, 
                                                                         Sorted_Beta_Perp_Error_Array, Style_List, Eight_Panel_Labels, text_tuple_8=Beam_Tuple, file_name=f"{Correlation_Cutoff} {neutral_filename} {short_filename} Beta Parallel vs Beta Perp")
                    
                    
                    #Sorted_Beta_Res_Arra
                    
                    
                    Main_Sub_Data_Six_Panel_Plot(Sorted_Ordered_Beta_Array[:2], Sorted_Beta_Error_Array[:2], Sorted_Beta_Error_Array[:2], Sorted_Ordered_Beta_Array[:2], Sorted_Beta_Error_95th_Array[:2], Sorted_Beta_Error_95th_Array[:2], 
                                                 Sorted_Ordered_Beta_Array[:2], Sorted_Beta_Error_Array[:2], Sorted_Beta_Res_Array[:2], Style_List[:2], Six_Panel_Labels, file_name=f"{Correlation_Cutoff} {neutral_filename} {short_filename} Beta Error Comparisons")
                    
                    #x1_std = np.nanstd(xmain_data[0])
                    #x1_median = np.nanmean(xmain_data[0])
                    #x1_error_std = np.nanstd(xmain_data_error[0])
                    #x1_error_median = np.nanmedian(xmain_data_error[0])
                    
                    #sys.exit('Error Check')
                    
                    
#sys.exit('Graphing Finished')    

print('Done')
              