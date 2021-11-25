import pandas as pd
import numpy as np
import math as m
from matplotlib import pyplot as plt


def setupModelLightCurves (alertstream, templates, logger):

    # Deal with objects in the alertstream first
    for object in alertstream:
        
        # iterate through the different singleband lightcurves
        for filter in object['lightcurve']['raw_singlebands']:

            if filter in object['lightcurve']['model_singlebands']:
                rawdata = object['lightcurve']['raw_singlebands'][filter]
                modeldata = object['lightcurve']['model_singlebands'][filter]
                plotModelLightCurves('obj', rawdata, modeldata, object['objectId']+' -- '+filter, logger)
    
    # Deal with templates in the template datastore next
    for spec_type in templates:

        # iterate through each of the templates of the different spectral types
        for template in templates[spec_type]:

            # iterate through the different singleband lightcurves
            for filter in templates[spec_type][template]['lightcurve']['raw_singlebands']:

                if filter in templates[spec_type][template]['lightcurve']['model_singlebands']:
                    rawdata = templates[spec_type][template]['lightcurve']['raw_singlebands'][filter]
                    modeldata = templates[spec_type][template]['lightcurve']['model_singlebands'][filter]
                    plotModelLightCurves('temp', rawdata, modeldata, spec_type+' -- '+template+' -- '+filter, logger)
    return



def plotModelLightCurves(mode, rawdata, modeldata, title, logger):

    fig = plt.figure(figsize=(12, 7))
    plt.rcParams.update({'font.size': 24})
    axs = fig.add_subplot(111)

    if mode == 'obj':
        raw_xData = [epoch['phase'] for epoch in rawdata if 'candid' in epoch]
        raw_yData = [epoch['magpsf'] for epoch in rawdata if 'candid' in epoch]
        raw_yDataErr = [epoch['sigmapsf'] for epoch in rawdata if 'candid' in epoch]
        raw_xNonData = [epoch['phase'] for epoch in rawdata if 'candid' not in epoch]
        raw_yNonData = [epoch['magpsf'] for epoch in rawdata if 'candid' not in epoch]
        model_xData = modeldata[0]
        model_yData = modeldata[1]
        model_yDataErr = modeldata[2]
    
    if mode == 'temp':
        raw_xData = [epoch['phase'] for epoch in rawdata]
        raw_yData = [epoch['magpsf'] for epoch in rawdata]
        raw_yDataErr = [epoch['sigmapsf'] for epoch in rawdata]
        model_xData = modeldata[0]
        model_yData = modeldata[1]
        model_yDataErr = modeldata[2]


    axs.set_title(f'Raw Vs. Model For:   {title}')
    
    axs.errorbar(raw_xData, raw_yData, raw_yDataErr, c='black', ls='none', marker='o', markersize=5, zorder=10, label='Raw Data')
    if mode == 'obj':
        axs.scatter(raw_xNonData, raw_yNonData, c='black', marker='v', zorder=15)
    
    axs.plot(model_xData, model_yData, c='dimgrey', linestyle='--', zorder=10, label='Model Data')
    axs.fill_between(model_xData, model_yData - model_yDataErr, model_yData + model_yDataErr, color='gainsboro', zorder=5)

    handles, labels = axs.get_legend_handles_labels()
    axs.legend(handles, labels, loc="best")

    axs.set_xlabel(f"Phase [days]")
    axs.set_ylabel(f"AB Magnitude")
    axs.invert_yaxis()
    

    plt.show()
    
    return