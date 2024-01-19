import pandas as pd
import numpy as np
import os

def loadTemplates(logger):
   
    # create a temporary path to the templates subfolder
    temppath = os.path.abspath(os.getcwd())+'/fastfinder/templates/'
    
    # create list of the different spectral types available in the templates folder.
    spectral_types = {}
    try:
        template_folders = [folder for folder in os.listdir(temppath) if os.path.isdir(os.path.join(temppath, folder) ) ]
        template_folders.remove('__pycache__')
        template_folders.remove('references')
    except Exception as err:
        logger.critical(f'Unable to find the fastfinder templates directory -- ' + str(err))

    
    # iterate through each folder and load in the lightcurve for each template available.
    # store lightcurves in a dictionary keyed on the spectral type of the parent folder.
    for spec_type in template_folders:
        templates = {}
        
        # create a list of the template file names for the spectral type in loop.
        try:
            template_files = [files for files in os.listdir(temppath+f'/{spec_type}') if os.path.isfile(os.path.join(temppath+f'/{spec_type}', files) ) ]
        except Exception as err:
            logger.critical(f'Unable to find templates for spectral type: {spec_type} -- ' + str(err))

        # iterate through the list of template file names
        for template_name in template_files:
            objectset = {}
            temp_name = template_name.replace('.csv','')
            if temp_name == '.DS_Store':
                continue
            try:
                # fetch the csv file for the template photometry (lightcurve) and load into a pandas dataframe.
                template_photometry = pd.read_csv(temppath+f'/{spec_type}/{template_name}')
                # replace any nan's with empty strings in the dataframe
                template_photometry_nan_to_null = template_photometry.replace(np.nan, '', regex=True)
                # turn datframe into list of dictionaries.
                template_photometry_list = template_photometry_nan_to_null.to_dict('records')
                # round the values to get rid of the long decimal places produced during dataframe to dictionary conversion.
                # also turn any integers into floats.                
                for datapoint in template_photometry_list:
                    for key, value in datapoint.items():
                        if type(value) == float or type(value) == int:
                            datapoint[key] = round(float(value), 3)
                        else:
                            datapoint[key] = value
                # Add photometry object to templates dictionary 
                objectset['lightcurve'] = {'candidates':template_photometry_list, 'model_singlebands':{}, 'features':{}}
                templates[temp_name] = objectset 
            except Exception as err:
                logger.critical(f'Cannot load lightcurve for: {spec_type} - {template_name} -- ' + str(err))

        spectral_types[spec_type] = templates

    return spectral_types
