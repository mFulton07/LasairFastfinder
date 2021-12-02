import numpy as np
import math as m
from scipy.optimize import curve_fit

def modelLightCurves(alertstream, templates, logger):

    # split the multiband lightcurves of the objects in the alertstream and templates in template datastore into singleband lightcurves
    alertstream, templates = splitLightCurves(alertstream, templates, logger)

    # Templates exist already modelled
    # Need to produce models for only objects in the alertstream
    for object in alertstream:
        
        # iterate through the different singleband lightcurves
        for filter in object['lightcurve']['raw_singlebands']:

            # separate out the lightcurve into xy coords to use in lightcurve model creation
            singleband_lc = [epoch for epoch in object['lightcurve']['raw_singlebands'][filter] if 'candid' in epoch]
            xData = [epoch['phase'] for epoch in singleband_lc]
            yData = [epoch['magpsf'] for epoch in singleband_lc]
            yDataErr = [epoch['sigmapsf'] for epoch in singleband_lc]

            # if there is more than one epoch in the filter then create a lightcure model for the filter
            # should always be the case as raw singleband lightcurves are not created for filters with only one epoch
            if len(xData) > 1:
                xModel, yModel, yModelErr = polyCurveFitting(xData, yData, yDataErr, logger, object['objectId']+'-'+filter)
                #xModel, yModel, yModelErr = bazinCurveFitting(xData, yData, yDataErr, logger, object['objectId']+'-'+filter)
                object['lightcurve']['model_singlebands'][filter] = [xModel,yModel,yModelErr]

    return alertstream, templates



def splitLightCurves(alertstream, templates, logger):

    # Deal with objects in the alertstream first
    for object in alertstream:

        # extract the entire mutliband lightcurve and sort epochs by JD
        object_lc = [epoch for epoch in sorted(object['lightcurve']['candidates'], key=lambda d: d['jd'])]
        
        # separate the multiband lightcurve into its separate band lighcures
        object_lc_g = []
        object_lc_r = []
        for epoch in object_lc:
            if epoch['fid'] == 1:
                object_lc_g.append(epoch)
            elif epoch['fid'] == 2:
                object_lc_r.append(epoch)

        # loop through each single band lightcurve and append a phase variable w.r.t to explosion epoch
        # explosion epoch defined as the mid-point between the first detection and last deep non-detection
        # or first detection if there are no deep non-detections
        # deep non-detection defined as having identical or better seeing than the first detection minus the first detection error
        for lc_filter in [object_lc_g, object_lc_r]:

            if len(lc_filter) > 0:
                
                # find the JD of the first detection in the single filter lightcurve
                first_det_idx = next((idx for idx, epoch in enumerate(lc_filter) if 'candid' in epoch), None)
                # if all epochs in the single filter lightcurve are non-detections then skip over filter
                if first_det_idx == None:
                    lc_filter = []
                    continue
                else:
                    first_det_jd = lc_filter[first_det_idx]['jd']
                    first_det_mag_thold = lc_filter[first_det_idx]['magpsf'] - 0.5*lc_filter[first_det_idx]['sigmapsf']
                
                # make a list of all the non-detections that are deeper than and occur before the first detections
                # and get the JD of the latest non-detection to then estimate the JD of the explosion epoch
                non_dets = [epoch for epoch in lc_filter if 'candid' not in epoch and epoch['magpsf'] >= first_det_mag_thold and epoch['jd'] < first_det_jd]
                if len(non_dets) > 0:
                    last_non_det_jd = max(non_dets, key=lambda x:x['jd'])['jd']
                else:
                    last_non_det_jd = first_det_jd
                explosion_epoch_jd = first_det_jd - ((first_det_jd - last_non_det_jd) / 2)

                # append the phase variable to each epoch
                for epoch in lc_filter:
                    epoch['phase'] = round(epoch['jd'] - explosion_epoch_jd, 1)
        
        # finally add the separated singleband lightcurves to the lightcurve directory of the object in the alertstream 
        object['lightcurve']['raw_singlebands']['lsst-g'] = object_lc_g
        object['lightcurve']['raw_singlebands']['lsst-r'] = object_lc_r



    # Deal with templates in the template datastore next
    for spec_type in templates:

        # iterate through each of the templates of the different spectral types
        for template in templates[spec_type]:

            # extract the entire mutliband lightcurve
            template_lc = [epoch for epoch in templates[spec_type][template]['lightcurve']['candidates']]

            # separate the multiband lightcurve into its separate band lighcures
            template_lc_u = []
            template_lc_g = []
            template_lc_r = []
            template_lc_i = []
            template_lc_z = []
            template_lc_y = []
            template_lc_w = []
            template_lc_c = []
            template_lc_o = []
            for epoch in template_lc:
                if epoch['lsst-u'] != '':
                    template_lc_u.append({'phase':epoch['phase'], 'magpsf':epoch['lsst-u']})
                if epoch['lsst-g'] != '':
                    template_lc_g.append({'phase':epoch['phase'], 'magpsf':epoch['lsst-g']})
                if epoch['lsst-r'] != '':
                    template_lc_r.append({'phase':epoch['phase'], 'magpsf':epoch['lsst-r']})
                if epoch['lsst-i'] != '':
                    template_lc_i.append({'phase':epoch['phase'], 'magpsf':epoch['lsst-i']})
                if epoch['lsst-z'] != '':
                    template_lc_z.append({'phase':epoch['phase'], 'magpsf':epoch['lsst-z']})
                if epoch['lsst-y'] != '':
                    template_lc_y.append({'phase':epoch['phase'], 'magpsf':epoch['lsst-y']})
                if epoch['ps-w'] != '':
                    template_lc_w.append({'phase':epoch['phase'], 'magpsf':epoch['ps-w']})
                if epoch['atlas-c'] != '':
                    template_lc_c.append({'phase':epoch['phase'], 'magpsf':epoch['atlas-c']})
                if epoch['atlas-o'] != '':
                    template_lc_o.append({'phase':epoch['phase'], 'magpsf':epoch['atlas-o']})

            # finally add the separated singleband lightcurves to the lightcurve directory of the template in the template datastore
            if len(template_lc_u) > 0:
                singleband_lc = [epoch for epoch in template_lc_u]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-u'] = [xData,yData]
            if len(template_lc_g) > 0:
                singleband_lc = [epoch for epoch in template_lc_g]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-g'] = [xData,yData]
            if len(template_lc_r) > 0:
                singleband_lc = [epoch for epoch in template_lc_r]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-r'] = [xData,yData]
            if len(template_lc_i) > 0:
                singleband_lc = [epoch for epoch in template_lc_i]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-i'] = [xData,yData]
            if len(template_lc_z) > 0:
                singleband_lc = [epoch for epoch in template_lc_z]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-z'] = [xData,yData]
            if len(template_lc_y) > 0:
                singleband_lc = [epoch for epoch in template_lc_y]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-y'] = [xData,yData]
            if len(template_lc_w) > 0:
                singleband_lc = [epoch for epoch in template_lc_w]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['ps-w'] = [xData,yData]
            if len(template_lc_c) > 0:
                singleband_lc = [epoch for epoch in template_lc_c]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['atlas-c'] = [xData,yData]
            if len(template_lc_o) > 0:
                singleband_lc = [epoch for epoch in template_lc_o]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['atlas-o'] = [xData,yData]

    return alertstream, templates



def polyCurveFitting(xData, yData, yDataErr, logger, objectId):
    
    # define weights of the fitting points as the inverse of the error in the input lightcurve magnitudes
    # but if the errors are all zero in value, standardise weights to 1.0
    if max(yDataErr) > 0.0:
        weights = np.reciprocal(yDataErr)
    else:
        weights = np.ones(len(yDataErr))
    
    # define the order of the polynomial fit using the number of epochs in the input lightcurve
    if 2 <= len(xData) <= 4:
        deg = 1
    elif 5 <= len(xData) <= 14:
        deg = 2
    elif len(xData) > 15:
        deg = 3

    # fit an nth degree polynomial to the input lightcurve and obtain the coefficients of the fit
    # and obtain the uncertainties of the coefficients themselves 
    try:
        popt, pcov = np.polyfit(xData, yData, deg, w=weights, cov=True)
        perr = np.sqrt(np.diag(pcov))
    except ValueError as err:
        logger.warning(f'Unable to obtain polynomial covariance for: {objectId} -- ' + str(err))
        popt = np.polyfit(xData, yData, deg, w=weights, cov=False)
        perr = np.zeros(len(popt))

    # define timestep to be used in the generation of the phase of the output lightcurve
    # and then produce an array of phases between zero and max value of the phase of the input lightcurve + one extra timestep
    timestep = 0.1
    xModel = np.arange(min(xData), max(xData)+timestep, timestep)

    # create the polynomial function from the coefficients
    # and obtain the output lightcurve magnitudes based on polynomial function and input phases
    poly = np.poly1d(popt)
    yModel = poly(xModel)

    # prepare confidence level lightcurves
    # and obtain the confidence level lightcurve magnitudes based on polynomial function and input phases
    nstd = 3.0 # to draw 3-sigma intervals
    popt_up = popt + nstd * perr
    popt_dw = popt - nstd * perr
    poly_up = np.poly1d(popt_up)
    poly_dw = np.poly1d(popt_dw)
    yModel_up = poly_up(xModel)
    yModel_dw = poly_dw(xModel)

    # determine the overall model error based on the confidence level lightcurves
    yModel_up_err = abs(yModel - yModel_up)
    yModel_dw_err = abs(yModel - yModel_dw)
    yModel_err = (yModel_up_err + yModel_dw_err) / 2.0
    yModel_err = np.ones(len(yModel)) * 0.30


    return xModel, yModel, yModel_err



# Use curvefit procedure in python scipy for a "quick deduction" of the best-fit parameters
def bazinCurveFitting(xData, yData, yDataErr, logger, objectId):

    # define weights of the fitting points as the inverse of the error in the input lightcurve magnitudes
    # but if the errors are all zero in value, standardise weights to 1.0
    if max(yDataErr) > 0.0:
        weights = np.reciprocal([err**2 for err in yDataErr])
    else:
        weights = np.ones(len(yDataErr))

    # use curve_fit from scipy to best fit a Bazin function to the lightcurve
    popt, pcov = curve_fit(
        bazinModel, 
        np.array(xData), 
        np.array(yData),
        sigma = weights,
        maxfev=500000,
        p0=[1.0, 0.0, 0.0, 0.0, 0.0, 2.0, 20.0], #A=Amplitude, B=Background, beta=Plateau-Slope, gamma=Plateau-Duration T0=Pseudo-Start-Time, Trise=Rise-Time, Tfall=Fall-Time
        bounds=( (-np.inf, -np.inf, -np.inf, -np.inf, 0.00, -np.inf, -np.inf) , (np.inf, np.inf, np.inf, np.inf, 0.01, np.inf, np.inf) ) 
        #bounds=( (0.0, -0.97, -0.01, -np.inf, min(xdata)-50, 0.01, 1.0) , (100.0, 0.97, 0.0, np.inf, max(xdata)+100, 50.0, 300.0) ) 
        )
    pcov=[subl for subl in pcov if all(m.isfinite(x) for x in subl)]
    if len(pcov) != len(popt):
        logger.warning(f'Bazin covariance could not be estimated for: {objectId}')
        perr = np.zeros(len(popt))
    else:
        perr = np.sqrt(np.diag(pcov))

    # define timestep to be used in the generation of the phase of the output lightcurve
    # and then produce an array of phases between zero and max value of the phase of the input lightcurve + one extra timestep
    timestep = 0.1
    xModel = np.arange(min(xData), max(xData)+timestep, timestep)

    # prepare confidence level lightcurves
    # and obtain the confidence level lightcurve magnitudes based on polynomial function and input phases
    #nstd = 1.0 # to draw 1-sigma intervals
    #popt_up = popt + nstd * perr
    #popt_dw = popt - nstd * perr

    # determine the overall model error based on the confidence level lightcurves
    yModel = np.array(bazinModel(xModel, *popt))
    
    #yModel_up = bazinModel(xModel, *popt_up)
    #yModel_dw = bazinModel(xModel, *popt_dw)

    #yModel_up_err = abs(np.array(yModel) - np.array(yModel_up))
    #yModel_dw_err = abs(np.array(yModel) - np.array(yModel_dw))
    #yModel_err = (yModel_up_err + yModel_dw_err) / 2.0
    yModel_err = np.ones(len(yModel)) * 0.30


    return xModel, yModel, yModel_err

# 2-component Bazin model from 
# Villar, V. A., et al. "Supernova Photometric Classification Pipelines Trained on Spectroscopically Classified Supernovae from the Pan-STARRS1 Medium-deep Survey." 
# The Astrophysical Journal 884.1 (2019): 83.
def bazinModel(time, A, B, beta, gamma, T0, Trise, Tfall):

    F_bazin = []
    for t in time:

        # Define some of the expressions initially to make formulating the equation eaiser.
        Tplat          = gamma + T0
        t_T0           = t - T0
        exp_t_T0       = m.exp(-t_T0/Trise)
        t_Tplat        = t - Tplat
        exp_t_Tplat    = m.exp(-t_Tplat/Tfall)

        if t < Tplat:
            F = ((A + beta*t_T0) / (1 + exp_t_T0)) + B
        else:
            F = (((A + beta*gamma) * exp_t_Tplat) / (1 + exp_t_T0)) + B
        
        F_bazin.append(F)
    
    return F_bazin