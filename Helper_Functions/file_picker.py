#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue May 19 12:38:02 2026

@author: aidan-work
"""

from pathlib import Path
import os
#Used for file import ease
import tkinter as tk
import tkinter.filedialog
import re


def file_picker_gui(file_type, file_extension, path_format = 'True', path = 'Default'):
    
    
    # Get the absolute path to the directory containing the current script
    if path == 'Default':
        THIS_DIR = Path(__file__).resolve().parent
    else:
        THIS_DIR = path 

    filetypes = (
        (f'{file_type} files', f'*.{file_extension}'),
        ('All files', '*.*'),
    )

    # open-file dialog GUI
    root = tk.Tk()
    root.withdraw()
    filename = tk.filedialog.askopenfilename(
        title='Select a file...',
        filetypes=filetypes,
        initialdir=THIS_DIR,
    )
    root.destroy()
    
    # If the user closes the dialog or clicks cancel, exit gracefully
    if not filename:
        print("Operation cancelled. No file selected.")
        return
    
    if path_format == 'True':
        
        filename = Path(filename)
        
    return filename 


def filename_extractor_loop(path = 'Default', extra_logic = '', print_option = True):
    
    if path == 'Default':
        THIS_DIR = Path(__file__).resolve().parent
    else:
        THIS_DIR = path 
    
    
    root = tk.Tk()
    root.withdraw()
    
    
    selected_file = tkinter.filedialog.askopenfilename(
        title="Select a file to match its directory and extension",
        initialdir=THIS_DIR
    )
    
    # If the user closes the dialog or clicks cancel, exit gracefully
    if not selected_file:
        print("Operation cancelled. No file selected.")
        return
    
    
    directory = os.path.dirname(selected_file)
    extension = os.path.splitext(selected_file)[1]
    
    #print(f"Target Directory: {directory}")
    #print(f"Target Extension: {extension}\n")
    
    file_list = []
    
    for filename in os.listdir(directory):
        # Ensure it matches the extension and is an actual file (not a subfolder)
        if filename.endswith(extension):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path) and extra_logic in filename:
                if print_option:
                    print(f"Found file: {filename}")
                try:
                   
                    file_list.append(file_path)
                    if print_option:
                        print(f"-> Successfully processed {filename}")
                except Exception as e:
                    print(f"-> Error reading {filename}: {e}")
    
    
    
    return file_list 
    


def version_sort_key(filename):
    # Find 'v' or 'V' followed by digit(s)
    match = re.search(r'v(\d+)', filename, re.IGNORECASE)
    
    if match:
        version = int(match.group(1))
        # Strip the '_v1' part to isolate filename
        base_name = re.sub(r'[_-]?v\d+', '', filename, flags=re.IGNORECASE)
    else:
        # Use -1 so unversioned files always first
        version = -1
        base_name = filename
        
    return (base_name, version)
    
    
    