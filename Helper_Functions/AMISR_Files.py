#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Dec 4 12:35:15 2026

@author: aidan-work
"""

import h5py as h5
import numpy as np
from file_picker import file_picker_gui, filename_extractor_loop
import glob 


def Open_AMISR(filename, error_flag = True, species_num = 0):
    # OPEN THE DATA FILE OF INTEREST
    f  = h5.File(filename, 'r')
    
    #Latitudes
    latitudes = f['MagneticLatitude']
    latitudesdata = latitudes[:,:]
    mag_latitudesdata = latitudesdata.astype(float)
    
    # CORRECTED GEOMAGNETIC longitude [deg]
    long = f['MagneticLongitude']
    longdata = long[:,:]
    mag_longdata = longdata.astype(float)  
    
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
    ion = species_num
    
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
    
    
    return (mag_latitudesdata, mag_longdata, actuallatdata, actuallongdata, beamcodesdata, epochData, altdata, nedata, dnedata, tidata,
dtidata, tedata, dtedata, actualkpardata, actualkperpdata)
    
    

#DON'T DO ERROR CORRECTION ON VELOCITY DATA
def Open_AMISR_vvels(vel_filename):
    
    
    f  = h5.File(vel_filename, 'r')

    # EPOCH TIME
    epoch2 = f['Time/UnixTime']
    vel_epochData = epoch2[:,:]
    vel_epochData = vel_epochData.astype(float)    


    # Derived vector velocity 
    vest = f['VectorVels/Vest']
    vestdata = vest[:,:,:]
    vestdata = vestdata.astype(float)    

    # Derived velocity error
    dvest = f['VectorVels/errVest']
    dvestdata = dvest[:,:,:]
    dvestdata = dvestdata.astype(float)    

    # CORRECTED GEOMAGNETIC LATITUDE [deg]
    lat = f['VectorVels/MagneticLatitude']
    vel_latdata = lat[:,:]
    vel_latdata = vel_latdata.astype(float)     

    f.close()
    
    return (vel_epochData, vestdata, dvestdata, vel_latdata) 

