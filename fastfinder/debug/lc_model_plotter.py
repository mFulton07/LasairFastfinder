import pandas as pd
import numpy as np
import math as m
from matplotlib import pyplot as plt


def setupModelLightCurves (objectset, templates, logger):

    # Deal with objects in the list of objects first
    for object in objectset:
        
        # iterate through the different singleband lightcurves
        for filter in object['lightcurve']['raw_singlebands']:

            if filter in object['lightcurve']['model_singlebands']:
                rawdata = object['lightcurve']['raw_singlebands'][filter]
                modeldata = object['lightcurve']['model_singlebands'][filter]
                plotModelLightCurves('obj', rawdata, modeldata, object['objectId']+' -- '+filter, logger)
    
    # Deal with templates in the template datastore next
    for spec_type in templates:

        # take only the first template of the different spectral types
        first_template_key = list(templates[spec_type])[0]
        template = templates[spec_type][first_template_key]
        
        # iterate through the different singleband lightcurves
        for filter in template['lightcurve']['model_singlebands']:
            modeldata = template['lightcurve']['model_singlebands'][filter]
            plotModelLightCurves('temp', 0, modeldata, spec_type+' -- '+first_template_key+' -- '+filter, logger)

    return plt.show()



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
        model_xData = modeldata[0]
        model_yData = modeldata[1]

    if mode == 'obj':
        axs.set_title(f'Raw Vs. Model For:   {title}')
    elif mode == 'temp':
        axs.set_title(f'Model For:   {title}')

    if mode == 'obj':
        axs.errorbar(raw_xData, raw_yData, raw_yDataErr, c='black', ls='none', marker='o', markersize=5, zorder=15, label='Raw Data')
        axs.scatter(raw_xNonData, raw_yNonData, c='black', marker='v', zorder=15)
        axs.plot(model_xData, model_yData, c='dimgrey', linestyle='--', zorder=10, label='Model Data')
        axs.fill_between(model_xData, [a_i - b_i for a_i, b_i in zip(model_yData, model_yDataErr)], [a_i + b_i for a_i, b_i in zip(model_yData, model_yDataErr)], color='gainsboro', zorder=5)
    elif mode == 'temp':
        axs.plot(model_xData, model_yData, c='dimgrey', linestyle='--', zorder=10, label='Model Data')


    handles, labels = axs.get_legend_handles_labels()
    axs.legend(handles, labels, loc="best")

    axs.set_xlabel(f"Phase w.r.t First Detection [Days]")
    axs.set_ylabel(f"Apparent Magnitude [AB]")
    axs.invert_yaxis()
    
    return