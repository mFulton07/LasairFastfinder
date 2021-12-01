import numpy as np
import math as m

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
        # deep non-detection defined as having identical or better seeing than the first detection - first detection error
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



def modelLightCurves(alertstream, templates, logger):

    # split the multiband lightcurves of the objects in the alertstream and templates in template datastore into singleband lightcurves
    alertstream, templates = splitLightCurves(alertstream, templates, logger)

    # Now produce models for objects in the alertstream
    for object in alertstream:
        
        # iterate through the different singleband lightcurves
        for filter in object['lightcurve']['raw_singlebands']:

            # separate out the lightcurve into xy coords to use in lightcurve model creation
            singleband_lc = [epoch for epoch in object['lightcurve']['raw_singlebands'][filter] if 'candid' in epoch]
            xData = [epoch['phase'] for epoch in singleband_lc]
            yData = [epoch['magpsf'] for epoch in singleband_lc]
            yDataErr = [epoch['sigmapsf'] for epoch in singleband_lc]

            # if there is more than one epoch in the filter then create a lightcure model for the filter
            if len(xData) > 1:
                xModel, yModel, yModelErr = curveFitting(xData, yData, yDataErr, logger, object['objectId']+'-'+filter)
                object['lightcurve']['model_singlebands'][filter] = [xModel,yModel,yModelErr]

    return alertstream, templates



def curveFitting(xData, yData, yDataErr, logger, objectId):
    
    # define weights of the fitting points as the inverse of the error in the input lightcurve magnitudes
    # but if thw errors are all zero in value, standardise weights to 1.0
    if max(yDataErr) > 0.0:
        weights = np.reciprocal(yDataErr)
    else:
        weights = np.ones(len(yDataErr))
    
    # define the order of the polynomial fit using the number of epochs in the input lightcurve
    if 2 <= len(xData) <= 4:
        deg = 1
    elif 5 <= len(xData) <= 9:
        deg = 2
    elif 10 <= len(xData) <= 21:
        deg = 3
    elif 22 <= len(xData) <= 44:
        deg = 4
    elif 45 <= len(xData) <= 80:
        deg = 5
    elif 81 <= len(xData) <= 120:
        deg = 6
    else:
        deg = 12

    # fit a nth degree polynomial to the input lightcurve and obtain the coefficients of the fit
    # and obtain the uncertainties of the coefficients themselves 
    try:
        coeff, covar = np.polyfit(xData, yData, deg, w=weights, cov=True)
        coeffErr = np.sqrt(np.diag(covar))
    except ValueError as err:
        logger.warning(f'Unable to obtain polynomial covariance for: {objectId} -- ' + str(err))
        coeff = np.polyfit(xData, yData, deg, w=weights, cov=False)
        coeffErr = np.zeros(len(coeff))

    # define timestep to be used in the generation of the phase of the output lightcurve
    # and then produce an array of phases between zero and max value of the phase of the input lightcurve + one extra timestep
    timestep = 0.1
    xModel = np.arange(0.0, max(xData)+timestep, timestep)

    # create the polynomial function from the coefficients
    # and obtain the output lightcurve magnitudes based on polynomial function and input phases
    poly = np.poly1d(coeff)
    yModel = poly(xModel)


    # Determine unceretainly in output lightcurve magntiudes using min-max approach
    # need to reverse coefficient lists for purpose of loop (originally listed as highest order first)
    yModelErr = []
    coeff_reversed = coeff[::-1]
    coeffErr_reversed = coeffErr[::-1]
    for phase_idx, phase_val in enumerate(xModel):
        
        plu_dY = 0.0
        min_dY = 0.0
        for coeff_ord, coeff_val in enumerate(coeff_reversed):

            # find the y+dY value
            plu_dY += (coeff_val + coeffErr_reversed[coeff_ord]) * (phase_val**coeff_ord)
            # find the y-dY value
            min_dY += (coeff_val - coeffErr_reversed[coeff_ord]) * (phase_val**coeff_ord)

        dY1 = plu_dY - yModel[phase_idx]
        dY2 = yModel[phase_idx] - min_dY
        yModelErr.append((dY1 + dY2) / 2.0)


    return xModel, yModel, yModelErr