#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed May 28 15:02:46 2025

@author: aidan
"""

import numpy as np
from Suppress_Runtime_Warnings import suppress_runtime_warnings


@suppress_runtime_warnings
def is_outlier(points, thresh=3.5):
    """
    Returns a boolean array with True if points are outliers and False 
    otherwise.

    Parameters:
    -----------
        points : An numobservations by numdimensions array of observations
        thresh : The modified z-score to use as a threshold. Observations with
            a modified z-score (based on the median absolute deviation) greater
            than this value will be classified as outliers.

    Returns:
    --------
        mask : A numobservations-length boolean array.

    References:
    ----------
        Boris Iglewicz and David Hoaglin (1993), "Volume 16: How to Detect and
        Handle Outliers", The ASQC Basic References in Quality Control:
        Statistical Techniques, Edward F. Mykytka, Ph.D., Editor. 
    """
    points = np.asarray(points, dtype=float)
    
    if len(points.shape) == 1:
        points = points[:, None]
    
    median = np.nanmedian(points, axis=0)
    
    # If the entire array is NaNs, return all False
    if np.all(np.isnan(median)):
        return np.zeros(points.shape[0], dtype=bool)
    
    #Calculate differences If an observation contains a NaN, its diff becomes NaN.
    diff = np.sum((points - median)**2, axis=-1)
    diff = np.sqrt(diff)
    
    #Calculate the MAD ignoring the NaN differences
    med_abs_deviation = np.nanmedian(diff)

    #Safeguard against division by zero if the dataset is highly repetitive
    if med_abs_deviation == 0:
        return np.zeros(diff.shape, dtype=bool)

    #Calculate modified Z-scores. (NaN rows remain NaN)
    modified_z_score = 0.6745 * diff / med_abs_deviation

    #Evaluate against threshold. (NaN > thresh safely evaluates to False)
    #Using np.greater with a 'where' clause avoids RuntimeWarnings for NaN
    mask = np.zeros_like(modified_z_score, dtype=bool)
    np.greater(modified_z_score, thresh, out=mask, where=~np.isnan(modified_z_score))

    return mask