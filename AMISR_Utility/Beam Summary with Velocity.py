#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu May 16 15:37:22 2024

@author: aidan
"""

import h5py as h5
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
import math
import datetime
import time
import pandas as pd


# CUSTOMIZE THE ALTITUDE SCALE (I RECOMMEND KEEPING BETWEEN 200 KM AND 400 KM)
alt_lowerlim = 200
alt_upperlim = 400

# CUSTOMIZE THE ION TEMPERATURE SCALE [K] 
# (POINTS WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
ti_upperlim = 2300
ti_lowerlim = 200

# CUSTOMIZE THE PLASMA/ELECTRON DENSITY SCALE [m-3 IN LOG SCALE!] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
nel_upperlim = 11.5
nel_lowerlim = 10.0

# CUSTOMIZE THE LINE-OF-SIGHT ION VELOCITY SCALE [m/s] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE KEPT SO DIFFUSION PROCESSES ARE VISIBLE)
losv_upperlim = 500
losv_lowerlim = -500

# CUSTOMIZE THE ELECTRON TEMPERATURE SCALE [K] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
te_upperlim = 3000
te_lowerlim = 500




# CUSTOMIZE THE TIME SCALE. TO PRINT ALL TIMES, SET whole = 'y'
whole = 'y'
year_start = 2018
month_start = 10
day_start = 7
hour_start = 12
minute_start = 0
second_start = 0
year_end = year_start
month_end = month_start
day_end = 8
hour_end = 0
minute_end = 0
second_end = 0



colorscale = 'viridis'
    
    
lp = 'Other'  
 
#Now read in imaging file

if lp == 'y':
    path = "RISR-N/Imaging_lp/"
else:
    path = "RISR-N/Other/"

    
# INSERT THE NAME OF THE h5 DATAFILE YOU HAVE DOWNLOADED AND WOULD LIKE TO PLOT

#TO DO- CHANGE SO THAT YOU DON'T HAVE TO CHANGE IN BOTH PLACES
filename = "scrapped20190419.001_lp_1min-fitcal.h5"
    
f  = h5.File(path+filename, 'r')


#Temp = f['Geomag']


latitudes = f['MagneticLatitude']
latitudesdata = latitudes[:,:]
latitudesdata = latitudesdata.astype(float)

# BEAM PARAMETERS (E.G. ELEVATION ANGLE, AZIMUTH, ETC)
beamcodes = f['BeamCodes']
beamcodesdata = beamcodes[:,:]
beamcodesdata = beamcodesdata.astype(float)    

# EPOCH TIME
#Time = f['Time']
epoch = f['UnixTime']
epochData = epoch[:,:]
epochData = epochData.astype(float)    

# ALTITUDE
alt = f['Altitude']
altdata = alt[:,:]/1000.#CONVERTING FROM METERS TO KILOMETERS
altdata = altdata.astype(float)    


#Data= f['FittedParams']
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

# LINE-OF-SIGHT ION VELOCITY [m/s]
losv = f['Fits']
losvdata = losv[:,:,:,ion,3]
losvdata = losvdata.astype(float)  



f.close()





# THIS CONVERTS EPOCH TIME TO UNIVERSAL TIME IN DATETIME
ut = [datetime.datetime(int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[0]), # YEAR
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[1]), # MONTH
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[2]), # DAY
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[3]), # HOUR
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[4]), # MINUTE
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[5])) # SECOND
                       for t in range(len(epochData))]



#print(ut[10].hour)

if whole == 'n':
    start_index = np.where([t.hour == hour_start and t.day == day_start for t in ut])[0][0]
    end_index = np.where([t.hour == hour_end and t.day == day_end for t in ut])[0][-1]
    
    
    
    

#Removes error prone data
# for tt in range(len(nedata)):
#   for ii in range(len(nedata[0])):
#     for jj in range(len(nedata[0,0])):
#       if nedata[tt,ii,jj] < dnedata[tt,ii,jj]:
#         nedata[tt,ii,jj] = np.NaN
#       if tidata[tt,ii,jj] <  dtidata[tt,ii,jj]:
#         tidata[tt,ii,jj] = np.NaN
#       if tedata[tt,ii,jj] < dtedata[tt,ii,jj]:
#         tedata[tt,ii,jj] = np.NaN
        
        
        
        
# THIS CONVERTS THE TIME LIMITS GIVEN INTO DATETIME
time_lowerlim = datetime.datetime(int(year_start), 
                                  int(month_start), 
                                  int(day_start), 
                                  int(hour_start), 
                                  int(minute_start), 
                                  int(second_start))  
time_upperlim = datetime.datetime(int(year_end), 
                                  int(month_end), 
                                  int(day_end), 
                                  int(hour_end), 
                                  int(minute_end), 
                                  int(second_end))  



if whole == 'y':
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
  
  
Temp_Angle1= []
Temp_Angle2 = []
# WE CYCLE THROUGH THE DIFFERENT BEAMS IN THE EXPERIMENT
for i in range(len(altdata)):
  print(beamcodesdata[i, 0])
  

  
  
  # A ROTATION IS PERFORMED SO THAT TIME IS ON THE X-AXIS AND ALTITUDE IS ON THE Y-AXIS
  z1 = np.transpose(nedata[:,i,:])
  z2 = np.transpose(losvdata[:,i,:])
  z3 = np.transpose(tedata[:,i,:])
  z4 = np.transpose(tidata[:,i,:])
  
  
 
  # A LOG BASE 10 IS APPLIED TO THE PLASMA DENSITY
  for t in range(len(z1)):
    for j in range(len(z1[0])):
        if z1[t,j] > 0.001:
          z1[t,j] = math.log(z1[t,j],10)


  if lp == 'n':
      if beamcodesdata[i,0] == 56954.0:
         Temp_Angle1 = z4
         E_Temp1 = z3 
         Plasma_Density1 = z1
         LOS_Vel1 = z2
         angle1 = (90 - beamcodesdata[i,2]) * math.pi/180
         altitude1 = altdata[i,:]
         latitude1 = latitudesdata[i,:]
         azimuth_angle1 = beamcodesdata[i,1] 
         beam1 = i + 1
         
      if beamcodesdata[i,0] == 60617.0:
         Temp_Angle2 = z4
         E_Temp2 = z3
         Plasma_Density2 = z1
         LOS_Vel2 = z2
         angle2 = (90 - beamcodesdata[i,2]) * math.pi/180
         altitude2 = altdata[i,:]
         latitude2 = latitudesdata[i,:]
         azimuth_angle2 = beamcodesdata[i,1]
         beam2 = i + 1
     
        
     
      if beamcodesdata[i, 0] == 65486.0 or beamcodesdata[i, 0] == 65306.0:
           Temp_Angle3 = z4
           E_Temp3 = z3 
           Plasma_Density3 = z1
           LOS_Vel3 = z2
           altitude3 = altdata[i,:]
           latitude3 = latitudesdata[i,:]
           azimuth_angle3 = beamcodesdata[i, 1]
           angle3 = 90 - beamcodesdata[i, 2]
           beam3 = i + 1
           
  elif lp == 'y': 
    if beamcodesdata[i,0] == 61856.0: #56051.0: #59405.0:  
       Temp_Angle1 = z4
       E_Temp1 = z3 
       Plasma_Density1 = z1
       LOS_Vel1 = z2
       angle1 = (90 - beamcodesdata[i,2]) * math.pi/180
       altitude1 = altdata[i,:]
       latitude1 = latitudesdata[i,:]
       azimuth_angle1 = beamcodesdata[i,1] 
       beam1 = i + 1
       
    if beamcodesdata[i,0] == 63137.0: #56792.0: #60644.0: 
       Temp_Angle2 = z4
       E_Temp2 = z3
       Plasma_Density2 = z1
       LOS_Vel2 = z2
       angle2 = (90 - beamcodesdata[i,2]) * math.pi/180
       altitude2 = altdata[i,:]
       latitude2 = latitudesdata[i,:]
       azimuth_angle2 = beamcodesdata[i,1]
       beam2 = i + 1
   
      
   
    if beamcodesdata[i, 0] == 65396.0:
         Temp_Angle3 = z4
         E_Temp3 = z3 
         Plasma_Density3 = z1
         LOS_Vel3 = z2
         altitude3 = altdata[i,:]
         latitude3 = latitudesdata[i,:]
         azimuth_angle3 = beamcodesdata[i, 1]
         angle3 = 90 - beamcodesdata[i, 2]
         beam3 = i + 1
        
    
       
       
Temp_Angle1[Temp_Angle1>7000] = np.NAN
Temp_Angle2[Temp_Angle2>7000] = np.NAN

Temp_Angle1[Temp_Angle1<0] = np.NAN
Temp_Angle2[Temp_Angle2<0] = np.NAN
       
       
if whole == 'n':
    Graph_Point1 = Temp_Angle1
    Graph_Point2 = Temp_Angle2
       
    Temp_Angle1 = Temp_Angle1[:, start_index:end_index]
    Temp_Angle2 = Temp_Angle2[:, start_index:end_index]
    Temp_Angle3 = Temp_Angle3[:, start_index:end_index]
    
    LOS_Vel1 = LOS_Vel1[:, start_index:end_index]
    LOS_Vel2 = LOS_Vel2[:, start_index:end_index]
    LOS_Vel3 = LOS_Vel3[:, start_index:end_index]
    
    E_Temp1 = E_Temp1[:, start_index:end_index]
    Plasma_Density1 = Plasma_Density1[:, start_index:end_index]
    
    E_Temp2 = E_Temp2[:, start_index:end_index]
    Plasma_Density2 = Plasma_Density2[:, start_index:end_index]
    
    E_Temp3 = E_Temp3[:, start_index:end_index]
    Plasma_Density3 = Plasma_Density3[:, start_index:end_index]
    
    full_ut = ut
    ut = ut[start_index:end_index]
    




lat1 = [] 
lat2 = []
difference_array = []
difference_lat = 10
#difference_alt = 1000

for i in range(np.size(latitude1)):
    for j in range(np.size(latitude2)):
        diff = abs(latitude1[i] - latitude2[j])
        
        if(diff < difference_lat and (200 < altitude1[i] < 400 and 200 < altitude2[j] < 400)):
            difference_latitude = diff
            difference_array = np.append(difference_array, diff)
            lat1 = np.append(lat1, i)
            lat2 = np.append(lat2, j)
            
            
        

#Pick either closest pair, next closest pair, or 3rd closest pair 
#difference_array = np.delete(difference_array, difference_array.argmin())
difference_array = np.delete(difference_array, difference_array.argmin())



n = difference_array.argmin()
lat1 = int(lat1[n])
lat2 = int(lat2[n])
difference = str(difference_array[n])[0:5]



Temp_Angle1_lat1 = Temp_Angle1[lat1,:]
Temp_Angle2_lat2 = Temp_Angle2[lat2,:]


Temp_Angle1_lat1 = np.array(pd.Series(Temp_Angle1_lat1).rolling(3, min_periods = 2).mean())
Temp_Angle2_lat2 = np.array(pd.Series(Temp_Angle2_lat2).rolling(3, min_periods = 2).mean())


LOS_Vel1_lat1 = LOS_Vel1[lat1,:]
LOS_Vel2_lat2 = LOS_Vel2[lat2,:]


#LOS_Vel_perpendicular = (LOS_Vel1_lat1 - LOS_Vel2_lat2*(np.cos(angle2)**2/np.cos(angle1)**2))/(np.sin(angle2)**2 - np.tan(angle1)**2 * np.cos(angle2)**2)

#LOS_Vel_parallel = (LOS_Vel2_lat2 - LOS_Vel_perpendicular * np.sin(angle1)**2)/(np.cos(angle1)**2)


T_perpendicular_Corrected = (Temp_Angle1_lat1 - Temp_Angle2_lat2*(np.cos(angle2)**2/np.cos(angle1)**2))/(np.sin(angle2)**2 - np.tan(angle1)**2 * np.cos(angle2)**2)
 
T_parallel_Corrected = (Temp_Angle2_lat2 - T_perpendicular_Corrected * np.sin(angle1)**2)/(np.cos(angle1)**2)


T_perpendicular_Corrected = np.array(pd.Series(T_perpendicular_Corrected).rolling(3, min_periods = 1).mean())
T_parallel_Corrected = np.array(pd.Series(T_parallel_Corrected).rolling(3, min_periods = 1).mean())



gridsize = (2, 1)
fig = plt.figure()
ax1 = plt.subplot2grid(gridsize, (0, 0), colspan = 1, rowspan = 1)
ax2 = plt.subplot2grid(gridsize, (1,0), colspan = 1, rowspan = 1)


l1, = ax1.plot(ut, Temp_Angle1_lat1, 'b', label = 'Beam 2')
l2, = ax1.plot(ut, Temp_Angle2_lat2, 'g', label = 'Beam 6')
l3, = ax2.plot(ut, T_perpendicular_Corrected, c = 'k', label = 'T Perpendicular')
l4, = ax2.plot(ut, T_parallel_Corrected, c = 'r', label = 'T Parallel')


ax1.set_xticklabels([])

date_form = DateFormatter("%d-%H")
ax1.xaxis.set_major_formatter(date_form)
ax2.xaxis.set_major_formatter(date_form)



ax2.set_xlabel('Universal Time [h]', fontsize=12)
ax2.tick_params(axis='x', labelsize= 12)
ax1.set_ylabel('Temperature K')
ax2.set_ylabel('Temperature K')

ax1.set_ylim(0, 3000)
ax2.set_ylim(0, 7000)
ax1.grid(True)
ax2.grid(True)

ax1.set_xticklabels([])

ax1.set_title('i) Beam {} and Beam {}'.format(beam1, beam2), fontsize=15, loc='left')
ax2.set_title('ii) Perpendicular and Parallel Temperature', fontsize=15, loc='left')

fig.legend((l1, l2, l3, l4), ('Beam {}'.format(beam1), 'Beam {}'.format(beam2), 'T Perpendicular', 'T Parallel'), loc = 'upper right')


#kb = 1.8 * 10**-23
#mn = 2.66 * 10**-26

#Beta_parallel = (T_parallel_Corrected - 1000) #/ (LOS_Vel_parallel)**2

#Beta_perpendicular = (T_perpendicular_Corrected - 1000) #/ (LOS_Vel_perpendicular)**2



# fig = plt.figure()
# plt.plot(ut, Beta_parallel, 'r', label = 'Beta Parallel')
# plt.plot(ut, Beta_perpendicular, 'k', label = 'Beta Perpendicular')
# plt.ylim(-1000, 1000)
# plt.legend(loc = 'best')












Temp_Angle_List = [Temp_Angle1, Temp_Angle2, Temp_Angle3]
LOS_Vel_List = [LOS_Vel1, LOS_Vel2, LOS_Vel3]
E_Temp_List = [E_Temp1, E_Temp2, E_Temp3]
Plasma_Density_List = [Plasma_Density1, Plasma_Density2, Plasma_Density3]
beam_list = [beam1, beam2, beam3]
azimuth_list = [azimuth_angle1, azimuth_angle2, azimuth_angle3]
elevation_list = [int(angle1*180/math.pi), int(angle2*180/math.pi), int(angle3)]
latitude_list = [latitude1, latitude2, latitude3]

for (E_Temp, Plasma_Density, beam, azimuth, elevation, Temp_Angle, LOS_Velocity, latitude) in zip(E_Temp_List, Plasma_Density_List, beam_list, azimuth_list, elevation_list, Temp_Angle_List, LOS_Vel_List, latitude_list):      
    gridsize = (4, 1)
    fig = plt.figure(figsize=(11,10.5))
    plt.gcf().autofmt_xdate()  
    fig.suptitle('Beam {}, Azimuth Angle={}, Elevation Angle={},'.format(beam, azimuth, elevation))
    ax1 = plt.subplot2grid(gridsize, (0,0), colspan=1, rowspan=1)
    ax2 = plt.subplot2grid(gridsize, (1,0), colspan=1, rowspan=1)
    ax3 = plt.subplot2grid(gridsize, (2,0), colspan=1, rowspan=1)
    ax4 = plt.subplot2grid(gridsize, (3,0), colspan=1, rowspan=1)
    
    
    
    
        
    
    
    
    if (latitude.all() != latitude3.all()):
        c1 = ax1.pcolor(ut, latitude, Temp_Angle, cmap=colorscale, vmin=ti_lowerlim, vmax=ti_upperlim)
        c2 = ax2.pcolor(ut, latitude,  E_Temp, cmap=colorscale, vmin=te_lowerlim, vmax=te_upperlim)
        c3 = ax3.pcolor(ut, latitude, Plasma_Density, cmap=colorscale, vmin=nel_lowerlim, vmax=nel_upperlim)
        c4 = ax4.pcolor(ut, latitude, LOS_Velocity, cmap=colorscale, vmin=losv_lowerlim, vmax=losv_upperlim)
    else:
        c1 = ax1.pcolor(ut, altitude3, Temp_Angle, cmap=colorscale, vmin=ti_lowerlim, vmax=ti_upperlim)
        c2 = ax2.pcolor(ut, altitude3,  E_Temp, cmap=colorscale, vmin=te_lowerlim, vmax=te_upperlim)
        c3 = ax3.pcolor(ut, altitude3, Plasma_Density, cmap=colorscale, vmin=nel_lowerlim, vmax=nel_upperlim)
        c4 = ax4.pcolor(ut, altitude3, LOS_Velocity, cmap=colorscale, vmin=losv_lowerlim, vmax=losv_upperlim)
        
        
        
    
       
    cbar = fig.colorbar(c1, ax=ax1)  
    cbar.ax.tick_params(labelsize=15)
    cbar.set_label(fontsize=15, label='[K]')
       
    cbar = fig.colorbar(c2, ax=ax2)
    cbar.ax.tick_params(labelsize=15)
    cbar.set_label(fontsize=15, label='[K]')
    
    cbar = fig.colorbar(c3, ax=ax3)
    cbar.ax.tick_params(labelsize=15)
    cbar.set_label(fontsize=15, label='[log, m-3]')
    
    cbar = fig.colorbar(c4, ax=ax4)
    cbar.ax.tick_params(labelsize=15)
    cbar.set_label(fontsize=15, label='[m/s]')
    
    
    # X-AXIS LABEL (TO SAVE SPACE, I AM ONLY LABELLING THE LOWEST PANEL)
    ax4.set_xlabel('Universal Time [h]', fontsize=15)
    ax4.tick_params(axis='x', labelsize= 10)
    
    
    ax1.axes.xaxis.set_visible(False)
    ax2.axes.xaxis.set_visible(False)
    ax3.axes.xaxis.set_visible(False)
    
    
    ax1.set_title('i) Line-of-Sight Ion Temperature Beam {}'.format(beam), fontsize=15, loc='left')
    ax2.set_title('ii) Electron Temperature Beam {}'.format(beam), fontsize=15, loc='left')
    ax3.set_title('iii) Plasma Density Beam {}'.format(beam), fontsize=15, loc='left')
    ax4.set_title('iv) Line-of-Sight Velocity Beam {}'.format(beam), fontsize=15, loc='left')
    
    
    
    
    # Y-AXIS LABELS 
    ax1.set_ylabel('Magnetic Latitude', fontsize=12)
    ax1.tick_params(axis='y', labelsize= 15)
    ax2.set_ylabel('Magnetic Latitude', fontsize=12)
    ax2.tick_params(axis='y', labelsize= 15)
    ax3.set_ylabel('Magnetic Latitude', fontsize=12)
    ax3.tick_params(axis='y', labelsize= 15)
    ax4.set_ylabel('Magnetic Latitude', fontsize=12)
    ax4.tick_params(axis='y', labelsize= 15)
    
    
    
    
    # THE ALTITUDE RANGE IS SET
    if latitude.all() != latitude3.all():
        ax1.set_ylim(min(latitude), max(latitude))
        ax2.set_ylim(min(latitude), max(latitude))
        #ax1.set_ylim(alt_lowerlim,alt_upperlim)
        #ax2.set_ylim(alt_lowerlim,alt_upperlim)
        ax3.set_ylim(min(latitude), max(latitude))
        ax4.set_ylim(min(latitude), max(latitude))
        #ax4.set_ylim(alt_lowerlim,alt_upperlim)
    else:
        ax1.set_ylim(alt_lowerlim,alt_upperlim)
        ax2.set_ylim(alt_lowerlim,alt_upperlim)
        ax3.set_ylim(alt_lowerlim,alt_upperlim)
        ax4.set_ylim(alt_lowerlim,alt_upperlim)
        
    
    # THE TIME RANGE IS SET  
    ax1.set_xlim(time_lowerlim,time_upperlim)
    ax2.set_xlim(time_lowerlim,time_upperlim)
    ax3.set_xlim(time_lowerlim,time_upperlim)
    ax4.set_xlim(time_lowerlim,time_upperlim)
      
    plotfile = 'RISR-N/Ion and Electron Temperatures and Line of Sight Velocity-beam{}-{}.png'.format(beam, filename)
    #ax1.grid(True)
    #ax2.grid(True)
    #ax3.grid(True)
    #ax4.grid(True)
    plt.savefig(plotfile)
  
 

  

  
  
  
  
  
  

