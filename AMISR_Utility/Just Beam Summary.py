#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Nov 30 16:03:14 2024

@author: aidan
"""

# IMPORT THE REQUIRED LIBRARIES (DO NOT TOUCH, UNLESS ALTERING THE CODE)
import h5py as h5
import numpy as np
import matplotlib.pyplot as plt
import math
import datetime
import time

# CUSTOMIZE THE ALTITUDE SCALE (I RECOMMEND KEEPING BETWEEN 200 KM AND 400 KM)
alt_lowerlim = 200
alt_upperlim = 400

# CUSTOMIZE THE TIME SCALE. TO PRINT ALL TIMES, SET whole = 'y'
whole = 'n'
yflag = 'alt'
year_start = 2014
month_start = 9
day_start = 14
hour_start = 17
minute_start = 0
second_start = 0
year_end = year_start
month_end = month_start
day_end = 14
hour_end = 21
minute_end = 0
second_end = 0

# CUSTOMIZE THE ION TEMPERATURE SCALE [K] 
# (POINTS WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
ti_upperlim = 3500
ti_lowerlim = 200

# CUSTOMIZE THE PLASMA/ELECTRON DENSITY SCALE [m-3 IN LOG SCALE!] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
nel_upperlim = 12.0
nel_lowerlim = 11.0

# CUSTOMIZE THE LINE-OF-SIGHT ION VELOCITY SCALE [m/s] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE KEPT SO DIFFUSION PROCESSES ARE VISIBLE)
losv_upperlim = 500
losv_lowerlim = -500

# CUSTOMIZE THE ELECTRON TEMPERATURE SCALE [K] 
# (DATA WITH AN ERROR GREATER THAN THE MEASUREMENT ARE REMOVED)
te_upperlim = 4000
te_lowerlim = 1000

# CUSTOMIZE THE PATH TO THE DATAFILE RELATIVE TO THE CODE
path = "/home/aidan-work/Desktop/NJIT-Research/Aidan_Thayer/AMISR_Data_Figures/RISR-N/Anisotropy_Project/High_Temp/Confirmed_Event_Files/"

# INSERT THE NAME OF THE h5 DATAFILE YOU HAVE DOWNLOADED AND WOULD LIKE TO PLOT
filename = 'scrapped_Angle_Info_20140911.001_lp_1min-fitcal.h5'


# THIS OPTION ALLOWS YOU TO SELECT THE COLOR SCALE YOU WOULD LIKE TO USE. 'jet' IS
# A COMMON OPTION, BUT IF YOU ARE COLOR BLIND YOU MAY CONSIDER 'viridis'
colorscale = 'viridis'


################################################################################
################################################################################
# UNLESS YOU ARE CUSTOMIZING THIS CODE, THERE IS NO NEED TO EDIT BELOW THIS LINE
################################################################################
################################################################################

# THIS OPENS THE DATA FILE OF INTEREST
f  = h5.File(path+filename, 'r')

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

# LINE-OF-SIGHT ION VELOCITY [m/s]
losv = f['Fits']
losvdata = losv[:,:,:,ion,3]
losvdata = losvdata.astype(float)    

# CORRECTED GEOMAGNETIC LATITUDE [deg]
lat = f['MagneticLatitude']
latdata = lat[:,:]
latdata = latdata.astype(float)       

# CORRECTED GEOMAGNETIC LONGITUDE [deg]
long = f['MagneticLongitude']
longdata = long[:,:]
longdata = longdata.astype(float)  

#Radar K vectors perperndicular and parallel to geomagnetic field
#REQUIRED FOR ASPECT ANGLE CALCULATION 
actualkperp = f['kpe']
actualkperpdata = actualkperp[:,:]
actualkperpdata = actualkperpdata.astype(float)

actualkpar = f['kpar']
actualkpardata = actualkpar[:,:]
actualkpardata = actualkpardata.astype(float)



# THIS CLOSES THE DATA FILE
f.close() 

# THIS CONVERTS EPOCH TIME TO UNIVERSAL TIME IN DATETIME
ut = [datetime.datetime(int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[0]), # YEAR
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[1]), # MONTH
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[2]), # DAY
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[3]), # HOUR
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[4]), # MINUTE
                       int(time.gmtime((epochData[t,0]+epochData[t,1])/2)[5])) # SECOND
                       for t in range(len(epochData))]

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

# IF whole = 'y', ALL TIMES ARE OUTPUTTED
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
  
#ERRONEOUS POINTS ARE REMOVED (COMMENT THIS OUT TO VIEW ALL MEASUREMENTS)
# for tt in range(len(nedata)):
#   for ii in range(len(nedata[0])):
#     for jj in range(len(nedata[0,0])):
#       if nedata[tt,ii,jj] < dnedata[tt,ii,jj]:
#         nedata[tt,ii,jj] = np.NaN
#       if tidata[tt,ii,jj] < dtidata[tt,ii,jj]:
#         tidata[tt,ii,jj] = np.NaN
#       if tedata[tt,ii,jj] < dtedata[tt,ii,jj]:
#         tedata[tt,ii,jj] = np.NaN

#WE CYCLE THROUGH THE DIFFERENT BEAMS IN THE EXPERIMENT
for i in range(len(altdata)):
  print(beamcodesdata[i, 0])

#line for running just one beam    
  #if beamcodesdata[i,0] == 56954.0 or beamcodesdata[i,0] == 60617.0 or beamcodesdata[i, 0] == 65486.0 or beamcodesdata[i, 0] == 65306.0: #beamcodesdata[i, 0] == 65486.0 or beamcodesdata[i, 0] == 65306.0:
  if True == True:
      
      aspect_angle1 = np.arctan2(actualkpardata[i, :], actualkperpdata[i, :])
      aspect_angle1_deg = round(np.nanmean(aspect_angle1 * (180/np.pi)), 2)
       
# THIS ESTABLISHES THE SIZE AND LOCATION OF THE DIFFERENT SUBPLOTS
      gridsize = (4, 1)
      fig = plt.figure(figsize=(11,10.5))
      plt.subplots_adjust(hspace = 0.3)
      plt.gcf().autofmt_xdate()  
      fig.suptitle('Beam {}, Aspect Angle={}, Elevation Angle={}'.format(i + 1,int(beamcodesdata[i,1]),int(beamcodesdata[i,2])))
      ax1 = plt.subplot2grid(gridsize, (0,0), colspan=1, rowspan=1)
      ax2 = plt.subplot2grid(gridsize, (1,0), colspan=1, rowspan=1)
      ax3 = plt.subplot2grid(gridsize, (2,0), colspan=1, rowspan=1)
      ax4 = plt.subplot2grid(gridsize, (3,0), colspan=1, rowspan=1)
    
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
    
      
      if yflag == 'alt':
          ydata = altdata
          y_label = 'Altitude [km]'
          ylim_tup = (alt_lowerlim,alt_upperlim)
      elif yflag == 'lat':
          ydata = latdata
          y_label = 'Magnetic Latitude [deg]'
          ylim_tup = (min(latdata[i,:]), max(latdata[i,:]))
      else:
          break 
      
      c1 = ax1.pcolor(ut, ydata[i,:], z4, cmap=colorscale, vmin=ti_lowerlim, vmax=ti_upperlim)
      c2 = ax2.pcolor(ut, ydata[i,:], z1, cmap=colorscale, vmin=nel_lowerlim, vmax=nel_upperlim)
      c3 = ax3.pcolor(ut, ydata[i,:], z3, cmap=colorscale, vmin=te_lowerlim, vmax=te_upperlim)  
      c4 = ax4.pcolor(ut, ydata[i,:], z2, cmap=colorscale, vmin=losv_lowerlim, vmax=losv_upperlim)
      
      cbar = fig.colorbar(c1, ax=ax1)  
      cbar.ax.tick_params(labelsize=15)
      cbar.set_label(fontsize=15, label='[K]')
      
      cbar = fig.colorbar(c2, ax=ax2)
      cbar.ax.tick_params(labelsize=15)
      cbar.set_label(fontsize=15, label='[log, m-3]')
    
      cbar = fig.colorbar(c3, ax=ax3)
      cbar.ax.tick_params(labelsize=15)
      cbar.set_label(fontsize=15, label='[K]')
    
      cbar = fig.colorbar(c4, ax=ax4)
      cbar.ax.tick_params(labelsize=15)
      cbar.set_label(fontsize=15, label='[m/s]')
    
    # X-AXIS LABEL (TO SAVE SPACE, I AM ONLY LABELLING THE LOWEST PANEL)
      ax4.set_xlabel('Universal Time [h]', fontsize=15)
      ax4.tick_params(axis='x', labelsize= 10)
      
      ax1.axes.xaxis.set_visible(False)
      ax2.axes.xaxis.set_visible(False)
      ax3.axes.xaxis.set_visible(False)
      ax1.set_title('i) Line-of-Sight Ion Temperature', fontsize=15, loc='left')
      ax2.set_title('ii) Plasma Density', fontsize=15, loc='left')
      ax3.set_title('iii) Electron Temperature', fontsize=15, loc='left')
      ax4.set_title('iv) Line of Sight Velocity', fontsize=15, loc='left')
    
    
    # Y-AXIS LABELS 
      ax1.set_ylabel(y_label, fontsize=14)
      ax1.tick_params(axis='y', labelsize= 15)
      ax2.set_ylabel(y_label, fontsize=14)
      ax2.tick_params(axis='y', labelsize= 15)
      ax3.set_ylabel(y_label, fontsize=14)
      ax3.tick_params(axis='y', labelsize= 15)
      ax4.set_ylabel(y_label, fontsize=14)
      ax4.tick_params(axis='y', labelsize= 15)
    
    
    
    # THE TIME RANGE IS SET  
      ax1.set_xlim(time_lowerlim,time_upperlim)
      ax2.set_xlim(time_lowerlim,time_upperlim)
      ax3.set_xlim(time_lowerlim,time_upperlim)
      ax4.set_xlim(time_lowerlim,time_upperlim)
      
      
      ax1.set_ylim(ylim_tup)
      ax2.set_ylim(ylim_tup)
      ax3.set_ylim(ylim_tup)
      ax4.set_ylim(ylim_tup)
      
    
    # THE FIGURE IS WRITTEN TO A FILE
      plotfile = path + 'beam{}-{}.png'.format(i+1,filename)
      ax1.grid(True)
      ax2.grid(True)
      ax3.grid(True)
      ax4.grid(True)  
      plt.savefig(plotfile)
      plt.cla()   # Clear axis
      plt.clf()   # Clear figure
      plt.close() # Close a figure window