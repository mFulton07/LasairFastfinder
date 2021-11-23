import pandas as pd
import numpy as np
import math as m
from matplotlib import pyplot as plt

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
    
    axs.errorbar(raw_xData, raw_yData, raw_yDataErr, c='gray', ls='none', marker='o', markersize=5, zorder=10, label='Raw Data')
    if mode == 'obj':
        axs.scatter(raw_xNonData, raw_yNonData, c='gray', marker='v', zorder=10)
    axs.plot(model_xData, model_yData, c='dimgray', linestyle='--', zorder=5, label='Model Data')

    handles, labels = axs.get_legend_handles_labels()
    axs.legend(handles, labels, loc="upper right")

    axs.set_xlabel(f"Phase [days]")
    axs.set_ylabel(f"AB Magnitude")
    axs.invert_yaxis()

    plt.show()
    
    return