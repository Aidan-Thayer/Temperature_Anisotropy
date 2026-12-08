#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Jul 25 14:35:17 2024

@author: aidan
"""

# IMPORT THE REQUIRED LIBRARIES
import h5py as h5
import numpy as np
import matplotlib.pyplot as plt
import datetime
import time
#import marppy as mp
import os
from pathlib import Path
#Used for file import ease
from file_picker import file_picker_gui, filename_extractor_loop
from Beam_ColorMap import Beam_Style, get_style_by_angle

# Get the absolute path to the directory containing the current script
THIS_DIR = Path(__file__).resolve().parent


# ALTITUDE SCALE (I RECOMMEND KEEPING BETWEEN 200 KM AND 400 KM)
alt_lowerlim = 150
alt_upperlim = 450


## Generally put standard or Marp, anything other than Marp will 
## cause normal lat/lon 
Coord_Mode ='Standard'

# INSERT THE NAME OF THE h5 DATAFILE YOU HAVE DOWNLOADED AND WOULD LIKE TO PLOT
#filename = 'scrapped20140911.001_lp_1min-fitcal.h5'

# CUSTOMIZE THE PATH TO THE DATAFILE RELATIVE TO YOUR SYSTEM
# Written this to specify to heating events not all my ISR files
#Pickle_Data_Path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/Anisotropy_Project/High_Temp/Pickle_Files'
Actual_Data_Path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/Anisotropy_Project/High_Temp/Confirmed_Event_Files/'

filename_list = filename_extractor_loop(Actual_Data_Path, extra_logic='h5', print_option = False)


folder_path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/Data_Files/Beam_Maps/'
if not os.path.exists(folder_path):
  os.makedirs(folder_path)
  print(f"Folder '{folder_path}' created.")
else:
  print(f"Folder '{folder_path}' already exists.")


#filename = file_picker_gui('h5', 'h5', path_format = False, path = Actual_Data_Path)

for filename in filename_list:
    
    filename_str = str(filename)
    file_start = filename_str.find('2')
    temp_filename = filename_str[file_start:]
    period_sep = temp_filename.find('.') + 4
    nice_filename = filename_str[file_start:file_start+period_sep]
        
    # THIS OPENS THE DATA FILE OF INTEREST
    f  = h5.File(filename, 'r')
    
    # BEAM PARAMETERS (E.G. ELEVATION ANGLE, AZIMUTH, ETC)
    beamcodes = f['BeamCodes']
    beamcodesdata = beamcodes[:,:]
    beamcodesdata = beamcodesdata.astype(float)    
    
    # EPOCH TIME
    epoch = f['UnixTime']
    epochData = epoch[:,:]
    epochData = epochData.astype(float)    
    
    # ALTITUDE
    alt = f['Altitude']
    altdata = alt[:,:]/1000.#CONVERTING FROM METERS TO KILOMETERS
    altdata = altdata.astype(float)    
    
    # CORRECTED GEOMAGNETIC LATITUDE [deg]
    lat = f['MagneticLatitude']
    latdata = lat[:,:]
    latdata = latdata.astype(float)       
    
    # CORRECTED GEOMAGNETIC LONGITUDE [deg]
    long = f['MagneticLongitude']
    longdata = long[:,:]
    longdata = longdata.astype(float)  
    
    actuallong = f['Longitude']
    actuallongdata = actuallong[:,:]
    actuallongdata = actuallongdata.astype(float)
    
    actuallat = f['Latitude']
    actuallatdata = actuallat[:,:]
    actuallatdata = actuallatdata.astype(float)
    
    actualkperp = f['kpe']
    actualkperpdata = actualkperp[:,:]
    actualkperpdata = actualkperpdata.astype(float)
    
    actualkpar = f['kpar']
    actualkpardata = actualkpar[:,:]
    actualkpardata = actualkpardata.astype(float)
    
    
    # THIS CLOSES THE DATA FILE
    f.close() 
    
    # # THIS CONVERTS EPOCH TIME TO UNIVERSAL TIME IN DATETIME
    # ut = [datetime.datetime(int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[0]), # YEAR
    #                        int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[1]), # MONTH
    #                        int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[2]), # DAY
    #                        int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[3]), # HOUR
    #                        int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[4]), # MINUTE
    #                        int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[5])) # SECOND
    #                        for t in range(len(epochData))]
    
    
    
    # # IF whole = 'y', ALL TIMES ARE OUTPUTTED
    
    # time_lowerlim = datetime.datetime(int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[0]),
    #                                     int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[1]), 
    #                                     int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[2]), 
    #                                     int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[3]), 
    #                                     int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[4]), 
    #                                     int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[5]))  
    # time_upperlim = datetime.datetime(int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[0]), 
    #                                     int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[1]), 
    #                                     int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[2]), 
    #                                     int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[3]), 
    #                                     int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[4]), 
    #                                     int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[5]))
    
    
    
    
    #M = mp.Marp(time_lowerlim, null = [90, 180, 10], alt = 180., coords = 'geo')
    
    #fig = plt.axes(projection = 'polar')  
    fig = plt.plot()
    plt.rcParams['figure.figsize'] = [16, 9]
    ii = 0
    
    
    
    #r = 6.371 * 10**3
    
    #beamloc = np.empty_like(longdata)
    # # THE 2D GEOMETRY OF THE BEAMS IN CORRECTED GEOMAGNETIC COORDINATES IS DRAWN 
    for ii in range(len(actuallongdata)):
        beamlat = []
        beamlong = []
        shortalt = []
        actuallat = []
        actuallon = []
        beam_kpar = []
        beam_kperp = []
        
        for jj in range(len(actuallongdata[0])):  
            
            if alt_lowerlim < altdata[ii,jj] and altdata[ii,jj] < alt_upperlim:
                
                Marplat, Marplong = actuallatdata[ii, jj], actuallongdata[ii, jj]
                test_kpar = actualkpardata[ii, jj]
                test_kperp = actualkperpdata[ii, jj]
                test_aspect = np.arctan2(test_kpar, test_kperp) * 180 / np.pi 
                test_style_tuple = get_style_by_angle(test_aspect, 18, 3)
                
                tempcolor = test_style_tuple[0]
                temphatch = test_style_tuple[1]
                plt.scatter(Marplong%360,Marplat, alpha = 0.8, s = 100, marker = temphatch, c = tempcolor)  
                
                  
                actuallat.extend([Marplat])
                beamlat.extend([latdata[ii,jj]])
                shortalt.extend([altdata[ii, jj]])
                if longdata[ii,jj] >= 180:
                    beamlong.extend([(longdata[ii,jj]-360)%360])
                    beam_kpar.extend([actualkpardata[ii, jj]])
                    beam_kperp.extend([actualkperpdata[ii, jj]])
                elif longdata[ii,jj] < 180:
                    beamlong.extend([(longdata[ii,jj])%360])
                    beam_kpar.extend([actualkpardata[ii, jj]])
                    beam_kperp.extend([actualkperpdata[ii, jj]])
                  
                  
                if actuallongdata[ii, jj] > 180:
                    actuallon.extend([Marplong%360])
                    beam_kpar.extend([actualkpardata[ii, jj]])
                    beam_kperp.extend([actualkperpdata[ii, jj]])
                elif actuallongdata[ii, jj] <= 180:
                    actuallon.extend([Marplong%360])
                    beam_kpar.extend([actualkpardata[ii, jj]])
                    beam_kperp.extend([actualkperpdata[ii, jj]])
                    
        
        
        
        med_kpar = np.nanmedian(beam_kpar)
        med_kperp = np.nanmedian(beam_kperp)
        text_aspect = np.round(np.arctan2(med_kpar, med_kperp) * 180 / np.pi, 2)         
        
        #aspect_angle = np.arctan2(beam_kpar, beam_kperp) * 180 / np.pi 
        #print(aspect_angle)
        elevation_angle = np.round((90. - beamcodesdata[ii,2]), 2)
        #mid_lon = actuallon[(len(actuallon)//2)] 
        end_lon = actuallon[0]
        plt.plot(actuallon,actuallat, c = 'k', ls = '--', linewidth=1)
        plt.text(actuallon[-1], actuallat[-1], 'Beam {} \n Aspect Angle {}'.format(ii + 1, text_aspect))
    
    
    if Coord_Mode == 'Marp':
        plt.xlabel('Marppy Longitude [deg]', fontsize = 16)  
        plt.ylabel('Marppy Latitude [deg]', fontsize = 16)  
    else:
        plt.xlabel('Corrected Geomagnetic Longitude [deg]', fontsize = 16)  
        plt.ylabel('Corrected Geomagnetic Latitude [deg]', fontsize = 16)  
    plt.title('Beam Locations in Corrected Geomagnetic Coordinates')  
    plt.grid(True)
    plotfile = folder_path + '/final-beam-map-Aspect Angle-{}-{}.png'.format(nice_filename, Coord_Mode)
    plt.savefig(plotfile, dpi = 600)
    plt.cla()   # Clear axis
    plt.clf()   # Clear figure
    plt.close() # Close a figure window
    
        