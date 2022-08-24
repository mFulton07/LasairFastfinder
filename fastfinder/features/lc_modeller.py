import numpy as np
import math as m
from scipy.optimize import curve_fit

def modelLightCurves(objectset, templates, logger):

    # split the multiband lightcurves of the objects in the list of objects and templates in template datastore into singleband lightcurves
    objectset, templates = splitLightCurves(objectset, templates, logger)

    # Templates exist already modelled
    # Need to produce models for only the objects
    for object in objectset:
        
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
                #xModel, yModel, yModelErr = polyCurveFitting(xData, yData, yDataErr, logger, object['objectId']+'-'+filter)
                xModel, yModel, yModelErr = polyResidualCurveFitting(xData, yData, yDataErr, logger, object['objectId']+'-'+filter)
                #xModel, yModel, yModelErr = scipyCurveFitting(xData, yData, yDataErr, logger, object['objectId']+'-'+filter)
                object['lightcurve']['model_singlebands'][filter] = [xModel,yModel,yModelErr]

    return objectset, templates



def splitLightCurves(objectset, templates, logger):

    # Deal with the objects first
    for object in objectset:

        # extract the entire multiband lightcurve and sort epochs by JD
        object_lc = [epoch for epoch in sorted(object['lightcurve']['raw_multibands'], key=lambda d: d['jd'])]

        
        # append a global phase value to the multiband lightcurve epochs
        # phase variable w.r.t to first detection in any filter
        first_det = [epoch for epoch in object_lc if 'candid' in epoch][0]
        for epoch in object_lc:
            epoch['phase'] = round(epoch['jd'] - first_det['jd'], 5)
        
        
        # separate the multiband lightcurve into its separate band lighcures
        object_lc_g = []
        object_lc_r = []
        for epoch in object_lc:
            if epoch['fid'] == 1:
                object_lc_g.append(epoch)
            elif epoch['fid'] == 2:
                object_lc_r.append(epoch)

        # loop through each single band lightcurve and append a synthetic final detection if applicable
        # synthetic final detection is based on the non-detection that occurs right after the real final detection
        for lc_filter in [object_lc_g, object_lc_r]:

            if len(lc_filter) > 0:
                
                # make a list of all the detections in the single band lightcurve
                all_dets_lst = [epoch for epoch in lc_filter if 'candid' in epoch]

                # make a list of all the non detections that occured after the real final detection
                if len(all_dets_lst) > 0:
                    final_det = all_dets_lst[-1]
                    post_non_dets_lst = [epoch for epoch in lc_filter if 'candid' not in epoch and epoch['jd'] > final_det['jd']]

                if len(post_non_dets_lst) > 0:
                    post_non_det = post_non_dets_lst[0]
                    synth_epoch = {
                        'candid': 'synthetic',
                        'jd': post_non_det['jd'],
                        'ra': final_det['ra'],
                        'dec': final_det['dec'],
                        'fid': post_non_det['fid'], 
                        'nid': final_det['nid'],
                        'magpsf': post_non_det['magpsf'],
                        'sigmapsf': 0.30, 
                        'magnr': None,
                        'sigmagnr': None,
                        'magzpsci': None,
                        'isdiffpos': final_det['isdiffpos'],
                        'ssdistnr':None,
                        'ssnamenr': None,
                        'drb': None,
                        'mjd': post_non_det['mjd'],
                        'since_now': post_non_det['since_now'],
                        'utc': final_det['utc'],
                        'phase': post_non_det['phase']}

                    # add the synthetic epoch
                    lc_filter.append(synth_epoch)
        
        # finally add the separated singleband lightcurves to the lightcurve directory of the object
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

    return objectset, templates



def polyCurveFitting(xData, yData, yDataErr, logger, objectId):
    
    # define weights of the fitting points as the inverse of the error in the input lightcurve magnitudes
    # but if the errors are all zero in value, standardise weights to 1.0
    if max(yDataErr) > 0.0:
        weights = np.reciprocal(yDataErr)
    else:
        weights = np.ones(len(yDataErr))
    
    # define the order of the polynomial fit using the number of epochs in the input lightcurve
    deg = m.floor(m.sqrt(len(xData)))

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



def polyResidualCurveFitting(xData, yData, yDataErr, logger, objectId):
    
    # define weights of the fitting points as the inverse of the error in the input lightcurve magnitudes
    # but if the errors are all zero in value, standardise weights to 1.0
    if max(yDataErr) > 0.0:
        weights = np.reciprocal([error**2 for error in yDataErr])
    else:
        weights = np.ones(len(yDataErr))
    
    # define the order of the polynomial fit using the number of epochs in the input lightcurve
    deg = m.ceil(m.sqrt(len(xData)))

    # fit an nth degree polynomial to the input lightcurve and obtain the coefficients of the fit
    popt = np.polyfit(xData, yData, deg, w=weights, cov=False)
    
    # define timestep to be used in the generation of the phase of the output lightcurve
    # and then produce an array of phases between zero and max value of the phase of the input lightcurve + one extra timestep
    timestep = 0.1
    xModel = np.arange(min(xData), max(xData)+timestep, timestep)

    # create the polynomial function from the coefficients
    # and obtain the output lightcurve magnitudes based on polynomial function and input phases
    poly = np.poly1d(popt)
    yModel = poly(xModel)

    # calculate the residuals between the real data and model data
    residuals = []
    for model_idx, model_point in enumerate(xModel):
        for data_idx, data_point in enumerate(xData):
            if round(model_point,1) == round(data_point,1):
                residual = (abs(yModel[model_idx] - yData[data_idx]) + yDataErr[data_idx]) * weights[data_idx]
                residuals.append(residual)
    
    # calculate the average error of the model fit
    avr_err = sum(residuals) / sum(weights)
    yModel_err = np.ones(len(yModel)) * avr_err


    return xModel, yModel, yModel_err



def scipyCurveFitting(xData, yData, yDataErr, logger, objectId):
    
    # define weights of the fitting points as the inverse of the error squared in the input lightcurve magnitudes
    # but if the errors are all zero in value, standardise weights to 1.0
    if max(yDataErr) > 0.0:
        weights = np.reciprocal([error**2 for error in yDataErr])
    else:
        weights = np.ones(len(yDataErr))
    
    # define the order of the polynomial fit using the number of epochs in the input lightcurve
    deg = m.ceil(m.sqrt(len(xData)))

    # fit an nth degree polynomial to the input lightcurve and obtain the coefficients of the fit
    # and obtain the uncertainties of the coefficients themselves
    if deg == 1:
        popt, pcov = curve_fit(firstOrderPoly, xData, yData, sigma=weights)
        perr = np.sqrt(np.diag(pcov))
    elif deg == 2:
        popt, pcov = curve_fit(secondOrderPoly, xData, yData, sigma=weights)
        perr = np.sqrt(np.diag(pcov))
    elif deg == 3:
        popt, pcov = curve_fit(thirdOrderPoly, xData, yData, sigma=weights)
        perr = np.sqrt(np.diag(pcov))
    elif deg == 4:
        popt, pcov = curve_fit(fourthOrderPoly, xData, yData, sigma=weights)
        perr = np.sqrt(np.diag(pcov))
    elif deg == 5:
        popt, pcov = curve_fit(fifthOrderPoly, xData, yData, sigma=weights)
        perr = np.sqrt(np.diag(pcov))
    elif deg > 5:
        popt, pcov = curve_fit(sixthOrderPoly, xData, yData, sigma=weights)
        perr = np.sqrt(np.diag(pcov))

    # print fit parameters and 1-sigma estimates
    print('fit parameter 1-sigma error')
    print('———————————–')
    for i in range(len(popt)):
        print(str(popt[i])+' +- '+str(perr[i]))
    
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
    nstd = 0.3 # to draw 3-sigma intervals
    popt_up = popt + (nstd*perr)
    popt_dw = popt - (nstd*perr)
    poly_up = np.poly1d(popt_up)
    poly_dw = np.poly1d(popt_dw)
    yModel_up = poly_up(xModel)
    yModel_dw = poly_dw(xModel)

    # determine the overall model error based on the confidence level lightcurves
    yModel_up_err = abs(yModel - yModel_up)
    yModel_dw_err = abs(yModel - yModel_dw)
    yModel_err = (yModel_up_err + yModel_dw_err) / 2.0
   
    return xModel, yModel, yModel_err

def firstOrderPoly(x, a, b):
    return a*x + b

def secondOrderPoly(x, a, b, c):
    return a*x*x + b*x + c

def thirdOrderPoly(x, a, b, c, d):
    return a*x*x*x + b*x*x + c*x + d

def fourthOrderPoly(x, a, b, c, d, e):
    return a*x*x*x*x + b*x*x*x + c*x*x + d*x + e

def fifthOrderPoly(x, a, b, c, d, e, f):
    return a*x*x*x*x*x + b*x*x*x*x + c*x*x*x + d*x*x + e*x + f

def sixthOrderPoly(x, a, b, c, d, e, f, g):
    return a*x*x*x*x*x*x + b*x*x*x*x*x + c*x*x*x*x + d*x*x*x + e*x*x + f*x + g