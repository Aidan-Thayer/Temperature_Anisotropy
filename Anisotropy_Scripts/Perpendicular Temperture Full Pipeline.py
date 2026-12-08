#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Aug 16 11:46:43 2024

@author: aidan
"""

import h5py as h5
import numpy as np
import math
import datetime
import time
#import aacgmv2
import sys #Useful for error checking interrupts 
from scipy.stats import spearmanr
from scipy.stats import t as studentt
import pandas as pd
import scipy.odr as odr
from scipy import constants as sciconsts
#import marppy as mp 
import pickle
import os 

#Used for file import ease
import glob 
from file_picker import file_picker_gui, filename_extractor_loop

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

k_b = sciconsts.k
#Should get a cite for this, just googled it 
m_neutral_oxygen = 2.6566962 * 10e-26

def Linear(B, x):
  return B[0] * x + B[1]


# CUSTOMIZE THE ALTITUDE SCALE (I RECOMMEND KEEPING BETWEEN 200 KM AND 400 KM)
alt_lowerlim = 200
alt_upperlim = 400


#Flag for mode choices are SSEBIT, World Day, or Imaginglp
Flag = 'Hot'
#Can Lower r from 0.7 to try and get more data 
Correlation_Cutoff_Array = [0.5]
#Stops error removal of temperature data before 
#True removes high error points
#Computing T perp or T parallel
#Useful for large beam experiments 
error_flag = True
#Input a small constant neutral wind speed to check effect of 
#neutral velocity on answer. Keep this less than order of ion velocity 
Neutral_speed = 0


#Set color scale for graphing
colorscale = 'viridis'


# CUSTOMIZE THE ION TEMPERATURE SCALE [K] 
# (POINTS WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
ti_upperlim = 5000
ti_lowerlim = 200

# CUSTOMIZE THE PLASMA/ELECTRON DENSITY SCALE [m-3 IN LOG SCALE!] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
nel_upperlim = 12 #10e10
nel_lowerlim = 9 #10e9

# CUSTOMIZE THE LINE-OF-SIGHT ION VELOCITY SCALE [m/s] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE KEPT SO DIFFUSION PROCESSES ARE VISIBLE)
losv_upperlim = 500
losv_lowerlim = -500

# CUSTOMIZE THE ELECTRON TEMPERATURE SCALE [K] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
te_upperlim = 3500
te_lowerlim = 500



# CUSTOMIZE THE PATH TO THE DATAFILE RELATIVE TO THE CODE

#This is how I have sorted my RISR-N Files, feel free to use your own system 
General_Data_Path = '/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/Data_Files/'

# This assumes the velocity path and temperature measurement path are different!!
velocity_path = General_Data_Path + "/Velocities/"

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



#file_picker_gui('h5', 'h5', path_format = False, path = Actual_Data_Path)    
filepath = file_picker_gui('h5', 'h5', path = path)
filename = str(filepath)

period_sep = filename.find('.') + 4
file_start = filename.find('2')

#Assuming standard naming convention 
#This grabs just the full date + the right number experiment for that day
#Experiment number is 3 digit numeral, need to go 1 past for indexing  
short_filename = filename[file_start:period_sep]
folder_path = path + short_filename


#Automatch relevant velocity file with glob
# Construct the pattern for glob
pattern = os.path.join(velocity_path, "{}*h5".format(short_filename))

# Find files matching the pattern
filename2 = glob.glob(pattern)[0]


# OPEN THE DATA FILE OF INTEREST
f  = h5.File(filename, 'r')


#Latitudes
latitudes = f['MagneticLatitude']
latitudesdata = latitudes[:,:]
latitudesdata = latitudesdata.astype(float)

# CORRECTED GEOMAGNETIC longitude [deg]
long = f['MagneticLongitude']
longdata = long[:,:]
longdata = longdata.astype(float)  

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


# PLASMA DENSITY [m-3]
ne = f['Ne']
nedata = ne[:,:,:]
nedata = nedata.astype(float)   

# ERROR IN PLASMA DENSITY [m-3]
dne = f['dNe']
dnedata = dne[:,:,:]
dnedata = dnedata.astype(float)  


# THE ION SPECIES IS SET
# 0 = O+, THE DOMINANT F-REGION ION. SOME DATAFILES OFFER, 1 = O2+, 2 = NO+ , 
# 3 = N2+ AND , 4 = N+, BUT I STRONGLY SUGGEST YOU DO NOT TOUCH THIS
ion = 0

# ION TEMPERATURE [K]
ti = f['Fits']
tidata = ti[:,:,:,ion,1]
tidata = tidata.astype(float)    

# ERROR IN ION TEMPERATURE [K]
dti = f['Errors']
dtidata = dti[:,:,:,ion,1]
dtidata = dtidata.astype(float)  

# ELECTRON TEMPERATURE [K]
te = f['Fits']
tedata = te[:,:,:,-1,1]  
tedata = tedata.astype(float)    

# ERROR IN ELECTRON TEMPERATURE [K]
dte = f['Errors']
dtedata = dte[:,:,:,-1,1]
dtedata = dtedata.astype(float)  

#Geographic longitude
actuallong = f['Longitude']
actuallongdata = actuallong[:,:]
actuallongdata = actuallongdata.astype(float)

#Geographic latitude
actuallat = f['Latitude']
actuallatdata = actuallat[:,:]
actuallatdata = actuallatdata.astype(float)


#Radar K vectors perperndicular and parallel to geomagnetic field
#REQUIRED FOR ASPECT ANGLE CALCULATION 
actualkperp = f['kpe']
actualkperpdata = actualkperp[:,:]
actualkperpdata = actualkperpdata.astype(float)

actualkpar = f['kpar']
actualkpardata = actualkpar[:,:]
actualkpardata = actualkpardata.astype(float)



f.close()



f  = h5.File(filename2, 'r')

# EPOCH TIME
epoch2 = f['Time/UnixTime']
epochData2 = epoch2[:,:]
epochData2 = epochData2.astype(float)    


# PLASMA DENSITY [m-3]
vest = f['VectorVels/Vest']
vestdata = vest[:,:,:]
vestdata = vestdata.astype(float)    

# PLASMA DENSITY [m-3]
dvest = f['VectorVels/errVest']
dvestdata = dvest[:,:,:]
dvestdata = dvestdata.astype(float)    

# CORRECTED GEOMAGNETIC LATITUDE [deg]
lat = f['VectorVels/MagneticLatitude']
latdata1 = lat[:,:]
latdata1 = latdata1.astype(float)     

f.close()






ut2 = [datetime.datetime(int(time.gmtime((epochData2[t,0]+epochData2[t,1])/2)[0]), # YEAR
                       int(time.gmtime((epochData2[t,0]+epochData2[t,1])/2)[1]), # MONTH
                       int(time.gmtime((epochData2[t,0]+epochData2[t,1])/2)[2]), # DAY
                       int(time.gmtime((epochData2[t,0]+epochData2[t,1])/2)[3]), # HOUR
                       int(time.gmtime((epochData2[t,0]+epochData2[t,1])/2)[4]), # MINUTE
                       int(time.gmtime((epochData2[t,0]+epochData2[t,1])/2)[5])) # SECOND
                       for t in range(len(epochData2))]



# THIS CONVERTS EPOCH TIME TO UNIVERSAL TIME IN DATETIME
ut = [datetime.datetime(int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[0]), # YEAR
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[1]), # MONTH
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[2]), # DAY
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[3]), # HOUR
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[4]), # MINUTE
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[5])) # SECOND
                       for t in range(len(epochData))]



#Try removing error filtering for Ganon storm
#ERRONEOUS POINTS ARE REMOVED (COMMENT THIS OUT TO VIEW ALL MEASUREMENTS)

if error_flag:
    
    for tt in range(len(nedata)):
      for ii in range(len(nedata[0])):
        for jj in range(len(nedata[0,0])):

            if nedata[tt,ii,jj] < dnedata[tt,ii,jj]:
              nedata[tt,ii,jj] = np.nan
            if tidata[tt,ii,jj] < dtidata[tt,ii,jj]:
              tidata[tt,ii,jj] = np.nan
              dtidata[tt, ii, jj] = np.nan
            if tedata[tt,ii,jj] < dtedata[tt,ii,jj]:
              tedata[tt,ii,jj] = np.nan
    

#CAN'T DO ERROR CORRECTION ON VELOCITY DATA
# for tt in range(len(vestdata)):
#   for ii in range(len(vestdata[0])):
#     for jj in range(len(vestdata[0,0])):
        
#         if vestdata[tt, ii, jj] < dvestdata[tt, ii, jj]:
#             vestdata[tt, ii, jj] = np.nan
        
        

#tidata[tidata > 7000] = np.NAN
tidata[tidata < 0] = np.nan
    
 
#sys.exit('Break')
     
z6 = np.transpose(vestdata[:,:,0])
z7 = np.transpose(vestdata[:,:,1])
z8 = np.transpose(vestdata[:,:,2])

z9 = np.transpose(dvestdata[:,:,0])
z10 = np.transpose(dvestdata[:,:,1])
z11 = np.transpose(dvestdata[:,:,2])

Flow_North = z6 
Flow_East = z7
Flow_Vertical = z8

Flow_North_Error = z9
Flow_East_Error = z10
Flow_Vertical_Error = z11


Total_Flow = np.sqrt(Flow_North**2 + Flow_East**2) #+ Flow_Vertical**2)
Total_Flow_Error = np.sqrt(Flow_North_Error**2 + Flow_East_Error**2) #+ Flow_Vertical_Error**2)

#sys.exit('Break')

latdata = np.empty((len(latdata1)))


for i in range(len(latdata1)):
  latdata[i] = (latdata1[i,0]+latdata1[i,1])/2
  



time_lowerlim = datetime.datetime(int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[0]),
                                    int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[1]), 
                                    int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[2]), 
                                    int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[3]), 
                                    int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[4]), 
                                    int(time.gmtime((epochData[0,0]+epochData[0,1])/2)[5]))  
time_upperlim = datetime.datetime(int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[0]), 
                                    int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[1]), 
                                    int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[2]), 
                                    int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[3]), 
                                    int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[4]), 
                                    int(time.gmtime((epochData[-1,0]+epochData[-1,1])/2)[5]))  


#Size of rolling interval and window in minutes
rolling_interval = 15
window_size = 120

time_difference = time_upperlim - time_lowerlim
time_difference_seconds = time_difference.total_seconds()
#Make nearest integer
time_difference_15_minute_intervals = math.floor(time_difference_seconds / (60. * rolling_interval) - window_size/rolling_interval) 

global_beta = []
global_time_lowerlim = 0
global_time_upperlim = 0


for delta_t in range(time_difference_15_minute_intervals):
    
    total_delta = delta_t * rolling_interval
    
    
    new_time_lowerlim = time_lowerlim + datetime.timedelta(minutes = total_delta)
    new_time_upperlim = time_lowerlim + datetime.timedelta(minutes = total_delta + window_size)
    
    #Move start and end index separately in case of weird sampling stuff that happens rarely 
    #Encountered / had to fix due to 6/5/2018 file large gap near 5/31 17:00-19:00
    
    #if new_time_lowerlim 
    
    try:
        
        try:
            
            try:
              start_index = np.where([t.hour == new_time_lowerlim.hour and t.day == new_time_lowerlim.day and t.minute == new_time_lowerlim.minute for t in ut])[0][0]  
            except:
               start_index = np.where([t.hour == new_time_lowerlim.hour and t.day == new_time_lowerlim.day and t.minute == new_time_lowerlim.minute - 1 for t in ut])[0][0]    
               new_time_lowerlim += datetime.timedelta(minutes = -1)
        except:
            start_index = np.where([t.hour == new_time_lowerlim.hour and t.day == new_time_lowerlim.day and t.minute == new_time_lowerlim.minute + 1 for t in ut])[0][0]
            new_time_lowerlim += datetime.timedelta(minutes = 1)
        
        try:
            try:    
                end_index = np.where([t.hour == new_time_upperlim.hour and t.day == new_time_upperlim.day and t.minute == new_time_upperlim.minute for t in ut])[0][-1] 
            except:
                end_index = np.where([t.hour == new_time_upperlim.hour and t.day == new_time_upperlim.day and t.minute == new_time_upperlim.minute - 1 for t in ut])[0][-1] 
                new_time_upperlim += datetime.timedelta(minutes = -1)
        
        except:
            end_index = np.where([t.hour == new_time_upperlim.hour and t.day == new_time_upperlim.day and t.minute == new_time_upperlim.minute + 1 for t in ut])[0][-1]
            new_time_upperlim += datetime.timedelta(minutes = -1)
            
    except: 
        
        print('Unable to find start or end index at {} {}'.format(new_time_lowerlim, new_time_upperlim))
        continue
    
    
    
    
    
    short_tidata = tidata[start_index:end_index, :, :]
    short_dtidata = dtidata[start_index:end_index, :, :]
    short_nedata = nedata[start_index:end_index, :, :]
    short_tedata = tedata[start_index:end_index, :, :]
    short_ut = ut[start_index: end_index]
    
    
    
    Beta_Array = np.ndarray([])
    Beta_Error_Array = np.ndarray([])
    
    for i in range(len(altdata)):
        
      #print(beamcodesdata[i, 0])
      
      
      # A ROTATION IS PERFORMED SO THAT TIME IS ON THE X-AXIS AND ALTITUDE IS ON THE Y-AXIS
      z1 = np.transpose(short_nedata[:,i,:])
      #z2 = np.transpose(losvdata[:,i,:])
      z3 = np.transpose(short_tedata[:,i,:])
      z4 = np.transpose(short_tidata[:,i,:])
      z5 = np.transpose(short_dtidata[:,i,:])
      
      
     
      # A LOG BASE 10 IS APPLIED TO THE PLASMA DENSITY
      for t in range(len(z1)):
         for j in range(len(z1[0])):
             if z1[t,j] > 0.001:
               z1[t,j] = math.log(z1[t,j],10)
              
      Temp_Angle1 = z4
      Temp_error1 = z5
      E_temp1 = z3
      Plasma_Density1 = z1
      #sys.exit('Break')
      
      angle1 = (90 - beamcodesdata[i,2])
      altitude1 = altdata[i,:]
      mag_latitude1 = latitudesdata[i,:]
      mag_longitude1 = longdata[i, :]
      latitude1 = actuallatdata[i, :]
      longitude1 = actuallongdata[i, :]
      azimuth_angle1 = beamcodesdata[i,1]  #* math.pi/180
      beam1 = i + 1
      
      aspect_angle1 = np.arctan2(actualkpardata[i, :], actualkperpdata[i, :])
      aspect_angle1_deg = aspect_angle1 * (180/np.pi)
      
      
      for l in range(len(altdata)):
          
          # A ROTATION IS PERFORMED SO THAT TIME IS ON THE X-AXIS AND ALTITUDE IS ON THE Y-AXIS
          new_z1 = np.transpose(short_nedata[:,l,:])
          #z2 = np.transpose(losvdata[:,i,:])
          new_z3 = np.transpose(short_tedata[:,l,:])
          new_z4 = np.transpose(short_tidata[:,l,:])
          new_z5 = np.transpose(short_dtidata[:,l,:])
          
          
         
          # A LOG BASE 10 IS APPLIED TO THE PLASMA DENSITY
          for a in range(len(new_z1)):
             for b in range(len(new_z1[0])):
                 if new_z1[a,b] > 0.001:
                   new_z1[a,b] = math.log(new_z1[a,b],10)
                  
          Temp_Angle2 = new_z4
          Temp_error2 = new_z5
          E_temp2 = new_z3
          Plasma_Density2 = new_z1
          angle2 = (90 - beamcodesdata[l,2])
          altitude2 = altdata[l,:]
          mag_latitude2 = latitudesdata[l,:]
          mag_longitude2 = longdata[l, :]
          latitude2 = actuallatdata[l, :]
          longitude2 = actuallongdata[l, :]
          azimuth_angle2 = beamcodesdata[l,1] * math.pi/180
          beam2 = l + 1
          
          aspect_angle2 = np.arctan2(actualkpardata[l, :], actualkperpdata[l, :])
          aspect_angle2_deg = aspect_angle2 * (180/np.pi)
          
          
          percent_NaN1 = np.sum(np.isnan(Temp_Angle1))/np.size(Temp_Angle1) * 100
          percent_NaN2 = np.sum(np.isnan(Temp_Angle2))/np.size(Temp_Angle2) * 100
          
          new_percent_NaN = np.sum(np.isnan(Plasma_Density1))/np.size(Plasma_Density1) * 100
          new_percent_NaN2 = np.sum(np.isnan(Plasma_Density2))/np.size(Plasma_Density2) * 100
          
          #Check what percent of row is NaN to see how much data is useful 
          #Note we later lower the NaN bar to 50% NaN or less 
          
          if(beamcodesdata[i, 0] != beamcodesdata[l, 0] and percent_NaN1 < 70 and percent_NaN2 < 70):
              
              for l1 in range(len(mag_latitude1)):
                  for adjacent in range(4): #range(len(latitude2)):
                      
                      
                      
                      l2 = adjacent + l1 - 2
                      
                      if l2 < np.size(mag_latitude1) and l2 >= 0:
                          row_percent_NaN1 = np.sum(np.isnan(Temp_Angle1[l1]))/np.size(Temp_Angle1[l1]) * 100
                          row_percent_NaN2 = np.sum(np.isnan(Temp_Angle2[l2]))/np.size(Temp_Angle2[l2]) * 100
                      else:
                          #Some random error value above 100
                          row_percent_NaN1 = 200.
                          row_percent_NaN2 = 200.
                          
                      
                      
                      #print(row_percent_NaN1, row_percent_NaN2)
                      
                      if(row_percent_NaN1 < 50 and row_percent_NaN2 < 50 and l2 < np.size(mag_latitude1) and l2 >= 0):
                          
                          r = spearmanr(Temp_Angle1[l1], Temp_Angle2[l2], nan_policy = 'omit')
                          
                      else:
                          r = [0]
                          
                      
                      ##Uses 0.5 as correlation cutoff to find best spot/peak     
                      if r[0] > 0.5 and 190 < altitude1[l1] < 410 and 190 < altitude2[l2] < 410:
                          
                          
                          #marp_latitude1, marp_longitude1 = M.geo2marp(mag_latitude1, mag_longitude1, height = altitude1)
                          #marp_latitude2, marp_longitude2 = M.geo2marp(mag_latitude2, mag_longitude2, height = altitude2)
                          
                          marp_latitude1 = mag_latitude1
                          marp_longitude1 = mag_longitude1
                          marp_latitude2 = mag_latitude2
                          marp_longitude2 = mag_longitude2
                          
                          
                          #print(r[0], altitude1[l1], altitude2[l2])
                          #print(angle1, angle2)
                          #if distance < final_distance and distance < 100:
                              
                          #Normally set to 10, try 5 for calibration, cases with lots or few beams    
                          angle_diff = 3.0   
                          if abs(aspect_angle1_deg[l1] - aspect_angle2_deg[l2]) > angle_diff and abs(90-aspect_angle1_deg[l1]) >= 3.0 and abs(90-aspect_angle2_deg[l2]) >= 3.0:
                              
                              
                              Temp_Angle1_alt = Temp_Angle1[l1]
                              Temp_Angle2_alt = Temp_Angle2[l2]
                           
                              Finite_index = np.isfinite(Temp_Angle1_alt) & np.isfinite(Temp_Angle2_alt)
                           
                           
                              Finite_Temp1 = Temp_Angle1_alt[Finite_index]
                              Finite_Temp2 = Temp_Angle2_alt[Finite_index]
                              Finite_ut = [short_ut[i] for i in np.where(Finite_index)[0]]
                              Finite_ut = np.array(Finite_ut)
                              
                              n_angle1 = aspect_angle1[l1]  #angle1 * math.pi/180.
                              n_angle2 = aspect_angle2[l2] #angle2 * math.pi/180.
                              
                              #Original angle1 > angle2
                              if n_angle1 > n_angle2:

                                  T_perpendicular = (Temp_Angle1[l1] - Temp_Angle2[l2]*(np.cos(n_angle1)**2/np.cos(n_angle2)**2))/(np.sin(n_angle1)**2 - np.tan(n_angle2)**2 * np.cos(n_angle1)**2)
                                   
                                  T_parallel = (Temp_Angle2[l2] - T_perpendicular * np.sin(n_angle2)**2)/(np.cos(n_angle2)**2)
                                  
                                  #T_perpendicular_max = (Temp_Angle1_max[l1] - Temp_Angle2_max[l2]*(np.cos(n_angle2)**2/np.cos(n_angle1)**2))/(np.sin(n_angle2)**2 - np.tan(n_angle1)**2 * np.cos(n_angle2)**2)
                                  #T_perpendicular_min = (Temp_Angle1_min[l1] - Temp_Angle2_min[l2]*(np.cos(n_angle2)**2/np.cos(n_angle1)**2))/(np.sin(n_angle2)**2 - np.tan(n_angle1)**2 * np.cos(n_angle2)**2)
                                  

                              #Original angle2 > angle1  
                              elif n_angle2 > n_angle1:
                                  T_perpendicular = (Temp_Angle2[l2] - Temp_Angle1[l1]*(np.cos(n_angle2)**2/np.cos(n_angle1)**2))/(np.sin(n_angle2)**2 - np.tan(n_angle1)**2 * np.cos(n_angle2)**2)
                                   
                                  T_parallel = (Temp_Angle1[l1] - T_perpendicular * np.sin(n_angle1)**2)/(np.cos(n_angle1)**2)
                                  
                                  #T_perpendicular_max = (Temp_Angle1_max[l1] - Temp_Angle2_max[l2]*(np.cos(n_angle2)**2/np.cos(n_angle1)**2))/(np.sin(n_angle2)**2 - np.tan(n_angle1)**2 * np.cos(n_angle2)**2)
                                  #T_perpendicular_min = (Temp_Angle1_min[l1] - Temp_Angle2_min[l2]*(np.cos(n_angle2)**2/np.cos(n_angle1)**2))/(np.sin(n_angle2)**2 - np.tan(n_angle1)**2 * np.cos(n_angle2)**2)
                                  
                                  
                              Temp_perp_error = Temp_error1[l1] + Temp_error2[l2]
                              Temp_parallel_error = Temp_perp_error[l1] + Temp_error2[l2]
                              
                              
                              Perp_std = np.nanstd(T_perpendicular)
                              Parallel_std = np.nanstd(T_parallel)
                              
                              for h in range(len(T_perpendicular)):
                                  
                                  if(abs(T_perpendicular[h]) < Temp_perp_error[h]):
                                      T_perpendicular[h] = np.nan
                                  if(abs(T_parallel[h]) < Temp_parallel_error[h]):
                                      T_parallel[h] = np.nan
                                      
                                      
                              
                                
                              T_perpendicular_Corrected = np.array(pd.Series(T_perpendicular).rolling(3, min_periods = 1).mean())
                              T_parallel_Corrected = np.array(pd.Series(T_parallel).rolling(3, min_periods = 1).mean())
                             
                              T_perpendicular_error_Corrected = np.array(pd.Series(Temp_perp_error).rolling(3, min_periods = 1).mean())
                              T_parallel_error_Corrected = np.array(pd.Series(Temp_parallel_error).rolling(3, min_periods = 1).mean())
                             
                             
                              Temp_Angle1_Corrected = np.array(pd.Series(Temp_Angle1[l1, :]).rolling(3, min_periods = 1).mean())
                              Temp_Angle2_Corrected = np.array(pd.Series(Temp_Angle2[l2, :]).rolling(3, min_periods = 1).mean())
                             
                              Temp_Angle1_error_Corrected = np.array(pd.Series(Temp_error1[l1, :]).rolling(3, min_periods = 1).mean())
                              Temp_Angle2_error_Corrected = np.array(pd.Series(Temp_error2[l2, :]).rolling(3, min_periods = 1).mean())

                              
 
                              linear_model = odr.Model(Linear)
                              
                              
                              
                              ##Deal with all NaN array
                              try: 
                                  T_perp_Corrected_median = np.nanmedian(T_perpendicular_Corrected)
                                  T_parallel_Corrected_median = np.nanmedian(T_parallel_Corrected)
                                  #Total_Flow_Mixed_median = np.nanmedian(Total_Flow_Mixed)
                              except RuntimeWarning:
                                  T_perp_Corrected_mean = 10000
                                  T_parallel_Corrected_mean = 10000
                              
                              
                              
                              #Get rid of non-physical T values / Remove crazy outlier values 
                              #Note using 25 for Total flow median since it has been squared 
                              positive_ind_temp = np.where((T_perpendicular_Corrected > 0) & (T_parallel_Corrected > 0) 
                                                    & (T_perpendicular_Corrected < T_perp_Corrected_median * 5) 
                                                    & (T_parallel_Corrected < T_parallel_Corrected_median * 5))[0]
                              
                              T_perpendicular_Corrected = T_perpendicular_Corrected[positive_ind_temp]
                              T_parallel_Corrected = T_parallel_Corrected[positive_ind_temp]
                              T_perpendicular_error_Corrected = T_perpendicular_error_Corrected[positive_ind_temp]
                              T_parallel_error_Corrected = T_parallel_error_Corrected[positive_ind_temp]
                              
                              
                              #I don't know if this is still necessary, I was doing this
                              #before the more stringent definition of strictly positive
                              idx = np.isfinite(T_perpendicular_Corrected) & np.isfinite(T_parallel_Corrected)  
                              
                              
                              
                              ##Deal with empty array
                              try: 
                                  T_perp_Corrected_mean = np.nanmean(T_perpendicular_Corrected)
                                  T_parallel_Corrected_mean = np.nanmean(T_parallel_Corrected)
                              except RuntimeWarning:
                                  T_perp_Corrected_mean = 0
                                  T_parallel_Corrected_mean = 0
                              
                              
                             
                                
                              if np.size(T_perpendicular_Corrected[idx]) > 3 and T_perp_Corrected_mean > 1000. and T_parallel_Corrected_mean > 1000. and T_perp_Corrected_mean > T_parallel_Corrected_mean:

                                  
                                  #Any Tn Works for this, doesn't matter, just an offset
                                  Tn = 1000. #500.
                                  
                                  Adjusted_T_perpendicular = T_perpendicular_Corrected - Tn
                                  Adjusted_T_parallel = T_parallel_Corrected - Tn
                                  
                                  
                                  #2 Kb divided by mass of atomic oxygen, is equal to 1040~ 
                                  Silly_Constant = (k_b * 2)/(m_neutral_oxygen)
                                  
                                  
                                  data = odr.RealData(Adjusted_T_perpendicular[idx], Adjusted_T_parallel[idx], sx = T_perpendicular_error_Corrected[idx], sy = T_parallel_error_Corrected[idx])
                            
                                  
                                  T_beta_initial = [0.5, 1000]
                                  
                                  odr_model_T = odr.ODR(data, linear_model, beta0=T_beta_initial)
                                  out = odr_model_T.run()
                                  
                                  
                                  # Temp_x_fit = np.linspace(np.nanmin(Adjusted_T_perpendicular), np.nanmax(Adjusted_T_perpendicular), 500)
                                  # Temp_y_fit = Linear(out.beta, Temp_x_fit)
                                  
                                  if 0 < abs(out.beta[0]) < 0.75 and out.beta[0] != T_beta_initial[0]:
                                      
                                      Beta_Array = np.append(Beta_Array, out.beta[0])
                                
    
    if np.size(Beta_Array) > 1:
        local_size = np.size(Beta_Array)
        print(local_size)  
        
    
    if np.size(Beta_Array) > np.size(global_beta) and np.size(Beta_Array) > 1:
        
        
        global_size = np.size(global_beta)
        local_size = np.size(Beta_Array)
        print(f'Bigger Beta Encountered {local_size} larger than {global_size}, overwriting new window to \n {new_time_lowerlim}')
        global_beta = Beta_Array 
        global_time_lowerlim = new_time_lowerlim
        global_time_upperlim = new_time_upperlim
        
        #print(global_time_lowerlim, global_time_upperlim)
        
        
                          
                          

print(global_time_lowerlim, global_time_upperlim)               

if global_time_lowerlim != 0:
    
    year_start = global_time_lowerlim.year
    month_start = global_time_lowerlim.month
    day_start = global_time_lowerlim.day 
    hour_start = global_time_lowerlim.hour
    minute_start = global_time_lowerlim.minute
    second_start = global_time_lowerlim.second
    year_end = global_time_upperlim.year
    month_end = global_time_upperlim.month
    day_end = global_time_upperlim.day 
    hour_end = global_time_upperlim.hour
    minute_end = global_time_upperlim.minute
    second_end = global_time_upperlim.second




    start_index = np.where([t.hour == hour_start and t.day == day_start and t.minute == minute_start for t in ut])[0][0]
    end_index = np.where([t.hour == hour_end and t.day == day_end and t.minute == minute_end for t in ut])[0][-1]



    tidata = tidata[start_index:end_index, :, :]
    dtidata = dtidata[start_index:end_index, :, :]
    nedata = nedata[start_index:end_index, :, :]
    tedata = tedata[start_index:end_index, :, :]
    ut = ut[start_index: end_index]
    ut2 = ut2[start_index : end_index]
    vestdata = vestdata[start_index: end_index, :, :]
    dvestdata = dvestdata[start_index: end_index, :, :]


    z6 = np.transpose(vestdata[:,:,0])
    z7 = np.transpose(vestdata[:,:,1])
    z8 = np.transpose(vestdata[:,:,2])

    z9 = np.transpose(dvestdata[:,:,0])
    z10 = np.transpose(dvestdata[:,:,1])
    z11 = np.transpose(dvestdata[:,:,2])

    Flow_North = z6 
    Flow_East = z7
    Flow_Vertical = z8

    Flow_North_Error = z9
    Flow_East_Error = z10
    Flow_Vertical_Error = z11


    Total_Flow = np.sqrt(Flow_North**2 + Flow_East**2) #+ Flow_Vertical**2)
    Total_Flow_Error = np.sqrt(Flow_North_Error**2 + Flow_East_Error**2) #+ Flow_Vertical_Error**2)





      
        
      
    for Correlation_Cutoff in Correlation_Cutoff_Array:
        
        final_distance = 1000
        #distance_arr = []
        #angle_diff = []
        
        Beta_Array = np.ndarray([])
        Beta_Error_Array = np.ndarray([])
        Beta_Error_95th_Array = np.ndarray([])
        Altitude1_Array = np.ndarray([])
        Altitude2_Array = np.ndarray([])
        Aspect1_Array = np.ndarray([])
        Aspect2_Array = np.ndarray([])
        Mag_Latitude1_Array = np.ndarray([])
        Mag_Latitude2_Array = np.ndarray([])
        Beam1_Array = np.ndarray([])
        Beam2_Array = np.ndarray([])
        Correlation_Array = np.ndarray([])
        
        Beta_Parallel_Array= np.ndarray([])
        Beta_Perp_Array = np.ndarray([])
        Beta_Parallel_Error_Array = np.ndarray([])
        Beta_Perp_Error_Array = np.ndarray([])
        Beta_Parallel_Error_95th_Array = np.ndarray([])
        Beta_Perp_Error_95th_Array = np.ndarray([])
        
        Beta_Res_Array = np.ndarray([])
        Beta_Parallel_Res_Array = np.ndarray([])
        Beta_Perp_Res_Array = np.ndarray([])
        
        Elevation_Ang_Array = np.ndarray([])
        Azimuth_Ang_Array = np.ndarray([])
        
        
        beam_arr_compare = np.array([0, 0])
        
        
        
        #M = mp.Marp(global_time_lowerlim, null = [90, 180, 10], alt = 180., coords = 'geo')
        
        
        
        for i in range(len(altdata)):
          
          print(beamcodesdata[i, 0])
          check = True
        
          
          
          # A ROTATION IS PERFORMED SO THAT TIME IS ON THE X-AXIS AND ALTITUDE IS ON THE Y-AXIS
          z1 = np.transpose(nedata[:,i,:])
          #z2 = np.transpose(losvdata[:,i,:])
          z3 = np.transpose(tedata[:,i,:])
          z4 = np.transpose(tidata[:,i,:])
          
          z5 = np.transpose(dtidata[:,i,:])
          
          
         
          # A LOG BASE 10 IS APPLIED TO THE PLASMA DENSITY
          for t in range(len(z1)):
             for j in range(len(z1[0])):
                 if z1[t,j] > 0.001:
                   z1[t,j] = math.log(z1[t,j],10)
                  
          Temp_Angle1 = z4
          Temp_error1 = z5
          E_temp1 = z3
          Plasma_Density1 = z1
          #sys.exit('Break')
          #print(Temp_Angle1[17, 1500])
          
          angle1 = (90 - beamcodesdata[i,2])
          altitude1 = altdata[i,:]
          mag_latitude1 = latitudesdata[i,:]
          mag_longitude1 = longdata[i, :]
          latitude1 = actuallatdata[i, :]
          longitude1 = actuallongdata[i, :]
          azimuth_angle1 = beamcodesdata[i,1]  #* math.pi/180
          beam1 = i + 1
          
          aspect_angle1 = np.arctan2(actualkpardata[i, :], actualkperpdata[i, :])
          aspect_angle1_deg = aspect_angle1 * (180/np.pi)

          
          for l in range(len(altdata)):
              
              # A ROTATION IS PERFORMED SO THAT TIME IS ON THE X-AXIS AND ALTITUDE IS ON THE Y-AXIS
              new_z1 = np.transpose(nedata[:,l,:])
              #z2 = np.transpose(losvdata[:,i,:])
              new_z3 = np.transpose(tedata[:,l,:])
              new_z4 = np.transpose(tidata[:,l,:])
              new_z5 = np.transpose(dtidata[:,l,:])
              
              
             
              # A LOG BASE 10 IS APPLIED TO THE PLASMA DENSITY
              for a in range(len(new_z1)):
                 for b in range(len(new_z1[0])):
                     if new_z1[a,b] > 0.001:
                       new_z1[a,b] = math.log(new_z1[a,b],10)
                      
              Temp_Angle2 = new_z4
              Temp_error2 = new_z5
              E_temp2 = new_z3
              Plasma_Density2 = new_z1
              angle2 = (90 - beamcodesdata[l,2])
              altitude2 = altdata[l,:]
              mag_latitude2 = latitudesdata[l,:]
              mag_longitude2 = longdata[l, :]
              latitude2 = actuallatdata[l, :]
              longitude2 = actuallongdata[l, :]
              azimuth_angle2 = beamcodesdata[l,1] * math.pi/180
              beam2 = l + 1
              
              aspect_angle2 = np.arctan2(actualkpardata[l, :], actualkperpdata[l, :])
              aspect_angle2_deg = aspect_angle2 * (180/np.pi)
              
              
              if(beamcodesdata[i, 0] != beamcodesdata[l, 0]):

                  
                  
                  beam_arr = [beam1, beam2]
                  beam_arr = np.sort(beam_arr)
                  
                  for l1 in range(len(mag_latitude1)):
                      for adjacent in range(4): #range(len(latitude2)):
                          
                          
                          
                          l2 = adjacent + l1 - 2
                          
                          if l2 < np.size(mag_latitude1) and l2 >= 0:
                              row_percent_NaN1 = np.sum(np.isnan(Temp_Angle1[l1]))/np.size(Temp_Angle1[l1]) * 100
                              row_percent_NaN2 = np.sum(np.isnan(Temp_Angle2[l2]))/np.size(Temp_Angle2[l2]) * 100
                          else:
                              #Some random error value above 100
                              row_percent_NaN1 = 200.
                              row_percent_NaN2 = 200.
                              
                          
                          
                          #print(row_percent_NaN1, row_percent_NaN2)
                          
                          if(row_percent_NaN1 < 50 and row_percent_NaN2 < 50):
                              
                              r = spearmanr(Temp_Angle1[l1], Temp_Angle2[l2], nan_policy = 'omit')
                              
                              
                          else:
                              r = [0]
                              
                          
                          
        
                          if r[0] > Correlation_Cutoff and 190 < altitude1[l1] < 410 and 190 < altitude2[l2] < 410:
                              
                              
                              
                              #marp_latitude1, marp_longitude1 = M.geo2marp(mag_latitude1, mag_longitude1, height = altitude1)
                              #marp_latitude2, marp_longitude2 = M.geo2marp(mag_latitude2, mag_longitude2, height = altitude2)
                              
                              marp_latitude1 = mag_latitude1
                              marp_longitude1 = mag_longitude1
                              marp_latitude2 = mag_latitude2
                              marp_longitude2 = mag_longitude2
                              
                              
                                  
                              #Normally set to 10, try 5 for calibration, cases with lots or few beams    
                              angle_diff = 3.0   
                              if abs(aspect_angle1_deg[l1] - aspect_angle2_deg[l2]) > angle_diff and abs(90-aspect_angle1_deg[l1]) >= 3.0 and abs(90-aspect_angle2_deg[l2]) >= 3.0: #and (np.equal(beam_arr, beam_arr_compare).all() == False):
                                  
                                  
                                  #print(r[0], altitude1[l1], altitude2[l2])
                                  
                                  #print(angle1, angle2)
                                  
                                  #print('distance calculated with library: ', distance)
                                  #print(beam1, beam2)
                                  
                                  l1_closest = 0
                                  l2_closest = 0
                                  
                                  
                                  difference_lat1 = 5.
                                  difference_lat2 = 5. 
                                  
                                  
                                  
                                  for v in range(len(latdata)):
                                      
                                      difference1 = latdata[v] - marp_latitude1[l1]
                                      difference2 = latdata[v] - marp_latitude2[l2] 
                                      
                                      #print(temp1, temp2)
                                      
                                      if (abs(difference1) <= difference_lat1):
                                          difference_lat1 = abs(difference1)
                                          l1_closest = v
                                          
                                      if (abs(difference2) <= difference_lat2):
                                          difference_lat2 = abs(difference2)
                                          l2_closest = v
                                          
                                            
                                          
                                        
                                  #print(latdata[l1_closest], latdata[l2_closest])
                                  
                                  #print(marp_latitude1[l1], marp_latitude2[l2])
                                  
                                  
                                  #sys.exit('Break')  
                                  
                                  
                                  Total_Flow_alt1 = Total_Flow[l1_closest]
                                  Total_Flow_Error_alt1 = Total_Flow_Error[l1_closest]
                                  
                                  Total_Flow_Error_alt2 = Total_Flow_Error[l2_closest]
                                  Total_Flow_alt2 = Total_Flow[l2_closest]
                                  
                                  
        
                                  if not os.path.exists(folder_path):
                                    os.makedirs(folder_path)
                                    #print(f"Folder '{folder_path}' created.")
                                  
                                    #continue 
                                    #print(f"Folder '{folder_path}' already exists.")
                                  #sys.exit('File Check')
                                  
                                  
                                  n_angle1 = aspect_angle1[l1] #angle1 * math.pi/180.
                                  n_angle2 = aspect_angle2[l2] #angle2 * math.pi/180.
                                  
                                  
                                  #Original angle1 > angle2
                                  if n_angle1 > n_angle2:
        
                                      T_perpendicular = (Temp_Angle1[l1] - Temp_Angle2[l2]*(np.cos(n_angle1)**2/np.cos(n_angle2)**2))/(np.sin(n_angle1)**2 - np.tan(n_angle2)**2 * np.cos(n_angle1)**2)
                                       
                                      T_parallel = (Temp_Angle2[l2] - T_perpendicular * np.sin(n_angle2)**2)/(np.cos(n_angle2)**2)
                                      
                                      
        
                                  #Original angle2 > angle1  
                                  elif n_angle2 > n_angle1:
                                      T_perpendicular = (Temp_Angle2[l2] - Temp_Angle1[l1]*(np.cos(n_angle2)**2/np.cos(n_angle1)**2))/(np.sin(n_angle2)**2 - np.tan(n_angle1)**2 * np.cos(n_angle2)**2)
                                       
                                      T_parallel = (Temp_Angle1[l1] - T_perpendicular * np.sin(n_angle1)**2)/(np.cos(n_angle1)**2)
                                      
                                      
                                      
                                  Temp_perp_error = Temp_error1[l1] + Temp_error2[l2]
                                  Temp_parallel_error = Temp_perp_error[l1] + Temp_error2[l2]
                                  
                                  
                                  Perp_std = np.nanstd(T_perpendicular)
                                  Parallel_std = np.nanstd(T_parallel)
                                  
                                  for h in range(len(T_perpendicular)):
                                      
                                      if(abs(T_perpendicular[h]) < Temp_perp_error[h]):
                                          T_perpendicular[h] = np.nan
                                      if(abs(T_parallel[h]) < Temp_parallel_error[h]):
                                          T_parallel[h] = np.nan
                                  
                                   
                                 
                                 
                                 # standardized_error1 = Temp_error1/np.nanmax(Temp_error1)
                                 # standardized_error2 = Temp_error2/np.nanmax(Temp_error2)
                                 
                                 # standardized_perp_error = Temp_perp_error/np.nanmax(Temp_perp_error)
                                 # standardized_parallel_error = Temp_parallel_error/np.nanmax(Temp_parallel_error)
                                 
                                  T_perpendicular_Corrected = np.array(pd.Series(T_perpendicular).rolling(3, min_periods = 1).mean())
                                  T_parallel_Corrected = np.array(pd.Series(T_parallel).rolling(3, min_periods = 1).mean())
                                 
                                  T_perpendicular_error_Corrected = np.array(pd.Series(Temp_perp_error).rolling(3, min_periods = 1).mean())
                                  T_parallel_error_Corrected = np.array(pd.Series(Temp_parallel_error).rolling(3, min_periods = 1).mean())
                                 
                                 
                                  Temp_Angle1_Corrected = np.array(pd.Series(Temp_Angle1[l1, :]).rolling(3, min_periods = 1).mean())
                                  Temp_Angle2_Corrected = np.array(pd.Series(Temp_Angle2[l2, :]).rolling(3, min_periods = 1).mean())
                                 
                                  Temp_Angle1_error_Corrected = np.array(pd.Series(Temp_error1[l1, :]).rolling(3, min_periods = 1).mean())
                                  Temp_Angle2_error_Corrected = np.array(pd.Series(Temp_error2[l2, :]).rolling(3, min_periods = 1).mean())
                                 
                                
                                      
                                 
                                
                                  linear_model = odr.Model(Linear)
                                 
                                  for zz in range(len(Total_Flow_alt1) - 1):
                                      
                                      if np.isnan(Total_Flow_alt1[zz]):
                                          Total_Flow_alt1[zz] = Total_Flow_alt2[zz] 
                                  
                                    
                                  
                                  Total_Flow_Mixed = (Total_Flow_alt1 - Neutral_speed) ** 2  
                                  Total_Flow_Mixed_Error = Total_Flow_Error_alt1 * 2
                                  
                                  
                                  
                                  T_perp_Corrected_median = np.nanmedian(T_perpendicular_Corrected)
                                  T_parallel_Corrected_median = np.nanmedian(T_parallel_Corrected)
                                  Total_Flow_Mixed_median = np.nanmedian(Total_Flow_Mixed)
                                  
                                  
                                  
                                  #Get rid of non-physical T values / Remove crazy outlier values 
                                  #Note using 25 for Total flow median since it has been squared 
                                  positive_ind = np.where((T_perpendicular_Corrected > 0) & (T_parallel_Corrected > 0) & 
                                                          (Total_Flow_Mixed < Total_Flow_Mixed_median * 25) 
                                                        & (T_perpendicular_Corrected < T_perp_Corrected_median * 5) 
                                                        & (T_parallel_Corrected < T_parallel_Corrected_median * 5))[0]
                                  
                                  
                                  
                                  if np.size(positive_ind) == 0:
                                      
                                      
                                      T_perp_Corrected_mean = 0.
                                      T_parallel_Corrected_mean  = 0.
                                      
                                      
                                  else:
                                      
                                      T_perpendicular_Corrected = T_perpendicular_Corrected[positive_ind]
                                      T_parallel_Corrected = T_parallel_Corrected[positive_ind]
                                      T_perpendicular_error_Corrected = T_perpendicular_error_Corrected[positive_ind]
                                      T_parallel_error_Corrected = T_parallel_error_Corrected[positive_ind]
                                      Total_Flow_Mixed = Total_Flow_Mixed[positive_ind]
                                      Total_Flow_Mixed_Error = Total_Flow_Mixed_Error[positive_ind]
                                      
                                      
                                      #I don't know if this is still necessary, I was doing this
                                      #before the more stringent definition of strictly positive
                                      idx = np.isfinite(T_perpendicular_Corrected) & np.isfinite(T_parallel_Corrected)  
                                      idx_more = np.isfinite(T_perpendicular_Corrected) & np.isfinite(T_parallel_Corrected) & np.isfinite(Total_Flow_Mixed)
                                      
                                      
                                      T_perp_Corrected_mean = np.nanmean(T_perpendicular_Corrected)
                                      T_parallel_Corrected_mean = np.nanmean(T_parallel_Corrected)
                                      
                                  
                                  
                                 
                                    
                                  if T_perp_Corrected_mean > 1000. and T_parallel_Corrected_mean > 1000. and T_perp_Corrected_mean > T_parallel_Corrected_mean:
                                        
                                        
                                        #Any Tn Works for this, doesn't matter, just an offset
                                        Tn = 1000. #500.
                                        
                                        Adjusted_T_perpendicular = T_perpendicular_Corrected - Tn
                                        Adjusted_T_parallel = T_parallel_Corrected - Tn
                                        
                                        
                                        
                                        #2 Kb divided by mass of atomic oxygen, is equal to 1040~ 
                                        #Use scipy constants here 
                                        Silly_Constant = (1.380649 * 10e-23 * 2)/(2.6566962 * 10e-26)
                                        
                                        
                                        data = odr.RealData(Adjusted_T_perpendicular, Adjusted_T_parallel, sx = T_perpendicular_error_Corrected, sy = T_parallel_error_Corrected)
                                        data_Beta_Parallel = odr.RealData(Total_Flow_Mixed, Adjusted_T_parallel * Silly_Constant, sx = Total_Flow_Mixed_Error, sy = T_parallel_error_Corrected * Silly_Constant)
                                        data_Beta_Perpendicular = odr.RealData(Total_Flow_Mixed, Adjusted_T_perpendicular * Silly_Constant, sx = Total_Flow_Mixed_Error, sy = T_perpendicular_error_Corrected * Silly_Constant)
                                        
                                        
                                        T_beta_initial = [0.5, 1000]
                                        
                                        odr_model_T = odr.ODR(data, linear_model, beta0=T_beta_initial)
                                        out = odr_model_T.run()
                                        
                                        
                                        Beta_initial = [0.30, 2000*Silly_Constant]
                                        
                                        odr_model_Beta_parallel = odr.ODR(data_Beta_Parallel, linear_model, beta0 = Beta_initial)
                                        odr_model_Beta_perpendicular = odr.ODR(data_Beta_Perpendicular, linear_model, beta0 = Beta_initial)
                                        
                                        out_Beta_parallel = odr_model_Beta_parallel.run()
                                        out_Beta_perpendicular = odr_model_Beta_perpendicular.run()
                                        
                                        
                                        # Temp_x_fit = np.linspace(np.nanmin(Adjusted_T_perpendicular), np.nanmax(Adjusted_T_perpendicular), 500)
                                        # Temp_y_fit = Linear(out.beta, Temp_x_fit)
                                        
                                        
                                        
                                        Beta_parallel_x_fit = np.linspace(np.nanmin(Total_Flow_Mixed), np.nanmax(Total_Flow_Mixed), 500)
                                        Beta_parallel_y_fit = Linear(out_Beta_parallel.beta, Beta_parallel_x_fit)
                                        
                                        
                                        Beta_perpendicular_x_fit = np.linspace(np.nanmin(Total_Flow_Mixed), np.nanmax(Total_Flow_Mixed), 500)
                                        Beta_perpendicular_y_fit = Linear(out_Beta_perpendicular.beta, Beta_perpendicular_x_fit)
                                        
                                        
                                        #out.pprint()
                                        
                                        
                                        
                                        
                                        if 0 < abs(out.beta[0]) < 0.75 and out.beta[0] != T_beta_initial[0]:
                                           
                                            
                                            # gc.collect()
                                            
                                            
                                            #Beta_parallel = out.beta[0]
                                            
                                            if check == True:
                                                print('Add Check Beam {}'.format(beam1))
                                                Elevation_Ang_Array = np.r_[Elevation_Ang_Array, angle1]
                                                Azimuth_Ang_Array = np.r_[Azimuth_Ang_Array, azimuth_angle1]    
                                                
                                                check = False
                                            
                                            
                                            
                                            DOF = len(Adjusted_T_perpendicular) - len(out.beta)
                                            DOF_More = len(Adjusted_T_perpendicular) - len(out.beta)
                                            
                                            
                                            Interval = studentt.interval(0.95, DOF)[1]
                                            Interval_More = studentt.interval(0.95, DOF_More)[1]
                                            
                                            
                                            Beta_Array = np.append(Beta_Array, out.beta[0])
                                            Beta_Error_Array = np.append(Beta_Error_Array, out.sd_beta[0])
                                            Beta_Error_95th_Array = np.append(Beta_Error_95th_Array, Interval * out.sd_beta[0])
                                            Beta_Res_Array = np.append(Beta_Res_Array, out.res_var)
                                            Altitude1_Array = np.append(Altitude1_Array, int(altitude1[l1]))
                                            Altitude2_Array = np.append(Altitude2_Array, int(altitude2[l2]))
                                            Aspect1_Array = np.append(Aspect1_Array, n_angle1)
                                            Aspect2_Array = np.append(Aspect2_Array, n_angle2)
                                            
                                            Mag_Latitude1_Array = np.append(Mag_Latitude1_Array, mag_latitude1[l1])
                                            Mag_Latitude2_Array = np.append(Mag_Latitude2_Array, mag_latitude2[l2])
                                            #Altitude_Array = np.append() 
                                            Beam1_Array = np.append(Beam1_Array, beam1)
                                            Beam2_Array = np.append(Beam2_Array, beam2)
                                            
                                            Correlation_Array = np.append(Correlation_Array, r[0])
                                            
                                            Beta_Parallel_Array = np.r_[Beta_Parallel_Array, out_Beta_parallel.beta[0]]
                                            Beta_Perp_Array = np.r_[Beta_Perp_Array, out_Beta_perpendicular.beta[0]]
                                            
                                            Beta_Parallel_Error_Array = np.r_[Beta_Parallel_Error_Array, out_Beta_parallel.sd_beta[0]]
                                            Beta_Parallel_Error_95th_Array = np.r_[Beta_Parallel_Error_95th_Array, Interval_More * out_Beta_parallel.sd_beta[0]]
                                            Beta_Parallel_Res_Array = np.r_[Beta_Parallel_Res_Array, out_Beta_parallel.res_var]
                                            Beta_Perp_Error_Array = np.r_[Beta_Perp_Error_Array, out_Beta_perpendicular.sd_beta[0]]
                                            Beta_Perp_Error_95th_Array = np.r_[Beta_Perp_Error_95th_Array, Interval_More * out_Beta_perpendicular.sd_beta[0]]
                                            Beta_Perp_Res_Array = np.r_[Beta_Perp_Res_Array, out_Beta_perpendicular.res_var]
                                            
                                            
            
     
        
     
                        
        if np.size(Beam1_Array) > 1:
            Beam1_Array = Beam1_Array[1:]
            Beam2_Array = Beam2_Array[1:]
            Altitude1_Array = Altitude1_Array[1:]
            Altitude2_Array = Altitude2_Array[1:]
            Aspect1_Array = Aspect1_Array[1:]
            Aspect2_Array = Aspect2_Array[1:]
            Correlation_Array = Correlation_Array[1:]
           
        
            Beta_Array = Beta_Array[1:] 
            Beta_Res_Array = Beta_Res_Array[1:] 
            Beta_Error_Array = Beta_Error_Array[1:]
            Beta_Error_95th_Array = Beta_Error_95th_Array[1:]
            
            
            Beta_Parallel_Array = Beta_Parallel_Array[1:]
            Beta_Parallel_Res_Array = Beta_Parallel_Res_Array[1:]
            Beta_Perp_Array = Beta_Perp_Array[1:]
            Beta_Perp_Res_Array = Beta_Perp_Res_Array[1:]
            Beta_Parallel_Error_Array = Beta_Parallel_Error_Array[1:]
            Beta_Perp_Error_Array = Beta_Perp_Error_Array[1:]
            Beta_Parallel_Error_95th_Array = Beta_Parallel_Error_95th_Array[1:]
            Beta_Perp_Error_95th_Array = Beta_Perp_Error_95th_Array[1:]
            
            
             
            Mag_Latitude1_Array = Mag_Latitude1_Array[1:]
            Mag_Latitude2_Array = Mag_Latitude2_Array[1:]
            
            Elevation_Ang_Array = Elevation_Ang_Array[1:]
            Azimuth_Ang_Array = Azimuth_Ang_Array[1:]
            
            
            print(np.size(Beta_Array))
            
            
            Beta_Beam_List = [[] for i in range(len(altdata))]
                                                                                  
            Other_Beam_List = [[] for i in range(len(altdata))]
            
            Other_Beam2_List = [[] for i in range(len(altdata))]
            
            Ordered_Beta_List = [[] for i in range(len(altdata))]
            
            
            #Going to try just using altitude 1 for now see where that takes us
            
            Altitude1_List = [[] for i in range(len(altdata))]
            
            Altitude2_List = [[] for i in range(len(altdata))]
            
            Aspect1_List = [[] for i in range(len(altdata))]
            
            Aspect2_List = [[] for i in range(len(altdata))]
            
            Mag_Latitude1_List = [[] for i in range(len(altdata))]
            
            Mag_Latitude2_List = [[] for i in range(len(altdata))]
            
            #Elevation_Ang_List = [[] for i in range(len(altdata))]
            
            #Azimuth_Ang_List = [[] for i in range(len(altdata))]
            
            Correlation_List = [[] for i in range(len(altdata))]
            
            Beta_Parallel_List = [[] for i in range(len(altdata))]
            
            Beta_Perp_List = [[] for i in range(len(altdata))]
            
            Beta_Parallel_Res_List = [[] for i in range(len(altdata))]
            
            Beta_Perp_Res_List = [[] for i in range(len(altdata))]
            
            Beta_Parallel_Error_List = [[] for i in range(len(altdata))]
            
            Beta_Perp_Error_List = [[] for i in range(len(altdata))]
            
            Beta_Parallel_Error_95th_List = [[] for i in range(len(altdata))]
            
            Beta_Perp_Error_95th_List = [[] for i in range(len(altdata))]
            
            Beta_Error_List = [[] for i in range(len(altdata))]
            
            Beta_Res_List = [[] for i in range(len(altdata))]
            
            Beta_Error_95th_List = [[] for i in range(len(altdata))]
            
            Beta_Ratio_List = [[] for i in range(len(altdata))]
            
            
            #Temporarily using this as compare 
            
            Beta_Compare_List = [[] for i in range(len(altdata))]
            
            Ratio_Ratios_List = [[] for i in range(len(altdata))]
            
            
            
            #Latitude1_Array = Latitude1_Array[Latitude1_Array > 0.5] 
                
            for (Beam1, Beam2, Beta, Altitude1, Altitude2, Aspect1, Aspect2, Latitude1, Latitude2, Correlation, Beta_Parallel, Beta_Perp, Beta_Parallel_Error, Beta_Perp_Error, Beta_Error, Beta_Parallel_Res, Beta_Perp_Res, 
                 Beta_Res, Beta_Parallel_95th, Beta_Perp_95th, Beta_95th) in zip(Beam1_Array, 
                Beam2_Array, Beta_Array, Altitude1_Array, Altitude2_Array, Aspect1_Array, Aspect2_Array, Mag_Latitude1_Array, Mag_Latitude2_Array, Correlation_Array, Beta_Parallel_Array, Beta_Perp_Array, 
                Beta_Parallel_Error_Array, Beta_Perp_Error_Array, Beta_Error_Array, Beta_Parallel_Res_Array, Beta_Perp_Res_Array,
                Beta_Res_Array, Beta_Parallel_Error_95th_Array, Beta_Perp_Error_95th_Array, Beta_Error_95th_Array):
                  
                
                
                
                for i in range(len(altdata)):
                    
                    #print(Beam1, i+1)
                    
                    
                    try:
                        Manual_Ratio = Beta_Parallel/Beta_Perp
                        Compare = Manual_Ratio / Beta
                        #Ratio_of_Ratio = Ratio / 
                        
                    except:
                        Ratio = np.nan
                        Compare = np.nan
                    
                    
                    
                    if Beam1 == i + 1:
                        Beta_Beam_List[i].append(Beam1)
                        Ordered_Beta_List[i].append(Beta)
                        Other_Beam_List[i].append(Beam2)
                        Altitude1_List[i].append(Altitude1)
                        Aspect1_List[i].append(Aspect1)
                        Aspect2_List[i].append(Aspect2)
                        Mag_Latitude1_List[i].append(Latitude1)
                        Correlation_List[i].append(Correlation)
                        Beta_Parallel_List[i].append(Beta_Parallel)
                        Beta_Perp_List[i].append(Beta_Perp)
                        Beta_Parallel_Error_List[i].append(Beta_Parallel_Error)
                        Beta_Perp_Error_List[i].append(Beta_Perp_Error)
                        Beta_Error_List[i].append(Beta_Error)
                        Beta_Ratio_List[i].append(Manual_Ratio)
                        Beta_Compare_List[i].append(Compare)
                        Beta_Error_95th_List[i].append(Beta_95th)
                        Beta_Perp_Error_95th_List[i].append(Beta_Perp_95th)
                        Beta_Parallel_Error_95th_List[i].append(Beta_Parallel_95th)
                        Beta_Res_List[i].append(Beta_Res)
                        Beta_Parallel_Res_List[i].append(Beta_Parallel_Res)
                        Beta_Perp_Res_List[i].append(Beta_Perp_Res)
        
        
        
                    elif Beam2 == i + 1:
                        Beta_Beam_List[i].append(Beam2)
                        Ordered_Beta_List[i].append(Beta)
                        Other_Beam_List[i].append(Beam1)
                        Altitude1_List[i].append(Altitude2)
                        Aspect1_List[i].append(Aspect2)
                        Aspect2_List[i].append(Aspect1)
                        Mag_Latitude1_List[i].append(Latitude2)
                        Correlation_List[i].append(Correlation)
                        Beta_Parallel_List[i].append(Beta_Parallel)
                        Beta_Perp_List[i].append(Beta_Perp)
                        Beta_Parallel_Error_List[i].append(Beta_Parallel_Error)
                        Beta_Perp_Error_List[i].append(Beta_Perp_Error)
                        Beta_Error_List[i].append(Beta_Error)
                        Beta_Ratio_List[i].append(Manual_Ratio)
                        Beta_Compare_List[i].append(Compare)
                        Beta_Error_95th_List[i].append(Beta_95th)
                        Beta_Perp_Error_95th_List[i].append(Beta_Perp_95th)
                        Beta_Parallel_Error_95th_List[i].append(Beta_Parallel_95th)
                        Beta_Res_List[i].append(Beta_Res)
                        Beta_Parallel_Res_List[i].append(Beta_Parallel_Res)
                        Beta_Perp_Res_List[i].append(Beta_Perp_Res)
                        
            
        
            
            Other_Beam_List = Other_Beam_List[1:]
            Beta_Beam_List = Beta_Beam_List[1:]
            Ordered_Beta_List = Ordered_Beta_List[1:]
            Mag_Latitude1_List = Mag_Latitude1_List[1:]
            Alitude1_List = Altitude1_List[1:]  
            Aspect1_List = Aspect1_List[1:]
            Aspect2_List = Aspect2_List[1:]
            
            Correlation_List = Correlation_List[1:]
            Beta_Parallel_List = Beta_Parallel_List[1:]
            Beta_Perp_List = Beta_Perp_List[1:]  
            Beta_Parallel_Error_List = Beta_Parallel_Error_List[1:]
            Beta_Perp_Error_List = Beta_Perp_Error_List[1:]
            Beta_Error_List = Beta_Error_List[1:]
            Beta_Ratio_List = Beta_Ratio_List[1:]
            Beta_Compare_List = Beta_Compare_List[1:]
            Beta_Error_95th_List = Beta_Error_95th_List[1:]
            Beta_Perp_Error_95th_List = Beta_Perp_Error_95th_List[1:]
            Beta_Parallel_Error_95th_List = Beta_Parallel_Error_95th_List[1:]
            Beta_Res_List = Beta_Res_List[1:]
            Beta_Parallel_Res_List = Beta_Parallel_Res_List[1:]
            Beta_Perp_Res_List = Beta_Perp_Res_List[1:]
            
            
            #Beam_Count = np.linspace(1, 11, 11)
            
            
            Variable_List_Sorted = [Other_Beam_List, Beta_Beam_List, Ordered_Beta_List, Mag_Latitude1_List, Altitude1_List, Aspect1_List, Aspect2_List, Correlation_List, Beta_Parallel_List,
                                    Beta_Perp_List, Beta_Parallel_Error_List, Beta_Perp_Error_List, Beta_Error_List, Beta_Ratio_List, 
                                    Beta_Compare_List, Beta_Error_95th_List, Beta_Parallel_Error_95th_List, Beta_Perp_Error_95th_List, 
                                    Beta_Res_List, Beta_Parallel_Res_List, Beta_Perp_Res_List, ut, ut2, Elevation_Ang_Array, Azimuth_Ang_Array]
                
            
            if Neutral_speed != 0:
                Flag = 'Hot With Neutral Speed {}'.format(Neutral_speed)
            
            
            pickle_file = '{}{} {} at {} Starting {} Ending {} Correlated Betas.pkl'.format(path, Flag, short_filename, Correlation_Cutoff, global_time_lowerlim, global_time_upperlim)
            with open(pickle_file, 'wb') as f:
                
                
                pickle.dump(Variable_List_Sorted, f)
                
                #pickle.dump(Variable_List_Beam_Sorted, f)
                #pickle.dump(Variable_List_Event_Sorted, f)
    


    