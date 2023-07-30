import numpy as np
import math as m
from datetime import datetime
import fastfinder.dustmaps.extinction as dust

def modelLightCurves(objectset, templates, logger):

    # split the multiband lightcurves of the objects in the list of objects and templates in template datastore into singleband lightcurves
    objectset, templates = splitLightCurves(objectset, templates, logger)

    # Correct each singleband lightcurve for galactic dust extinction
    objectset = dust.dustLightCurves(objectset, logger)

    # for the list of objects, stack detections that occur on the same night in the singleband lightcurves
    # additional filter step to remove objects that who individual filters are made up of singletons after stacking
    objectset = binLightCurves(objectset, logger)
    obj_name_str = ''
    for object in reversed(objectset):
        len_u_lc = len(object['lightcurve']['raw_singlebands']['lsst-u'])
        len_g_lc = len(object['lightcurve']['raw_singlebands']['lsst-g'])
        len_r_lc = len(object['lightcurve']['raw_singlebands']['lsst-r'])
        len_i_lc = len(object['lightcurve']['raw_singlebands']['lsst-i'])
        len_z_lc = len(object['lightcurve']['raw_singlebands']['lsst-z'])
        len_y_lc = len(object['lightcurve']['raw_singlebands']['lsst-y'])
        if len_u_lc < 2 and len_g_lc < 2 and len_r_lc < 2 and len_i_lc < 2 and len_z_lc < 2 and len_y_lc < 2:
            obj_name_str += object['objectId'] +' (<2dpt-after-stack), '
            objectset.remove(object)
            continue
    if len(obj_name_str) != 0:
        logger.info(f"{obj_name_str} - flagged for additional dumping!")
    if len(objectset) == 0:
        logger.warning("All objects were dumped! Cannot proceed with Fastfinder analysis.")
        exit()

    # templates exist already modelled
    # need to produce models for only the objects
    for object in objectset:
        
        
        # iterate through the different singleband lightcurves
        for filter in object['lightcurve']['raw_singlebands']:

            # separate out the lightcurve into xy coords to use in lightcurve model creation
            singleband_lc = object['lightcurve']['raw_singlebands'][filter]
            xData = [epoch['phase'] for epoch in singleband_lc]
            yData = [epoch['magpsf'] for epoch in singleband_lc]
            yDataErr = [epoch['sigmapsf'] for epoch in singleband_lc]

            # if there is more than one epoch in the filter then create a lightcure model for the filter
            # should always be the case as raw singleband lightcurves are not created for filters with only one epoch
            if len(xData) > 1:
                xModel, yModel, yModelErr = polyCurveFitting(xData, yData, yDataErr, logger, object['objectId']+'-'+filter)
                object['lightcurve']['model_singlebands'][filter] = [xModel,yModel,yModelErr]

    return objectset, templates



def splitLightCurves(objectset, templates, logger):

    # Deal with the objects first
    for object in objectset:

        # extract the entire multiband lightcurve
        object_lc = object['lightcurve']['raw_multibands']

        # append a global phase value to the multiband lightcurve epochs
        # phase variable w.r.t to first detection in any filter
        first_det = [epoch for epoch in object_lc if 'candid' in epoch][0]
        for epoch in object_lc:
            epoch['phase'] = round(epoch['jd'] - first_det['jd'], 5)
        
        # separate the multiband lightcurve into its singleband lighcures
        object_lc_u = []
        object_lc_g = []
        object_lc_r = []
        object_lc_i = []
        object_lc_z = []
        object_lc_y = []
        for epoch in object_lc:
            if epoch['fid'] == 1:
                object_lc_g.append(epoch)
            elif epoch['fid'] == 2:
                object_lc_r.append(epoch)

        # loop through each singleband lightcurve and append a synthetic final detection if applicable
        # synthetic final detection is based on the non-detection that occurs right after the real final detection
        for lc_filter in [object_lc_u, object_lc_g, object_lc_r, object_lc_i, object_lc_z, object_lc_y]:

            if len(lc_filter) > 0:
                
                # make a list of all the detections in the single band lightcurve
                all_dets_lst = [epoch for epoch in lc_filter if 'candid' in epoch]

                # make a list of all the deep non-detections that occured after the final real detection
                if len(all_dets_lst) > 0:
                    final_det = all_dets_lst[-1]
                    post_non_dets_lst = [epoch for epoch in lc_filter if 'candid' not in epoch and epoch['jd'] > final_det['jd']]

                    # if there are non-detections that match the criteria then use the earliest epoch
                    if len(post_non_dets_lst) > 0:
                        post_non_det = post_non_dets_lst[0]
                        
                        # reverse engineer a synthetic 3-simga mdetection from the 3-simga upper limit of the non-detection
                        dmag = 0.3
                        duJy = (10**((post_non_det['magpsf'] - 23.9) / -2.5)) / 3.03
                        uJy  = duJy / dmag
                        mag  = -2.5 * m.log10(uJy) + 23.9

                        # generate the metadata for the synthetic detection
                        synth_epoch = {
                            'candid': 'synthetic',
                            'jd': post_non_det['jd'],
                            'ra': final_det['ra'],
                            'dec': final_det['dec'],
                            'fid': post_non_det['fid'], 
                            'nid': final_det['nid'],
                            'magpsf': mag,
                            'sigmapsf': dmag, 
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
                        # add the synthetic epoch to the singleband lightcurve
                        lc_filter.append(synth_epoch)
                
                # make a list of all the deep non-detections that occured within five days before the real first detection
                if len(all_dets_lst) > 0:
                    first_det = all_dets_lst[0]
                    prior_non_dets_lst = post_non_dets_lst = [epoch for epoch in lc_filter if 'candid' not in epoch and epoch['jd'] < first_det['jd']]

                    # if there are non-detections that match the criteria then use the latest epoch
                    if len(prior_non_dets_lst) > 0:
                        prior_non_det = prior_non_dets_lst[-1]
                        
                        # reverse engineer a synthetic 3-simga mdetection from the 3-simga upper limit of the non-detection
                        dmag = 0.3
                        duJy = (10**((prior_non_det['magpsf'] - 23.9) / -2.5)) / 3.03
                        uJy  = duJy / dmag
                        mag  = -2.5 * m.log10(uJy) + 23.9

                        # generate the metadata for the synthetic detection
                        synth_epoch = {
                            'candid': 'synthetic',
                            'jd': prior_non_det['jd'],
                            'ra': final_det['ra'],
                            'dec': final_det['dec'],
                            'fid': prior_non_det['fid'], 
                            'nid': final_det['nid'],
                            'magpsf': mag,
                            'sigmapsf': dmag, 
                            'magnr': None,
                            'sigmagnr': None,
                            'magzpsci': None,
                            'isdiffpos': final_det['isdiffpos'],
                            'ssdistnr':None,
                            'ssnamenr': None,
                            'drb': None,
                            'mjd': prior_non_det['mjd'],
                            'since_now': prior_non_det['since_now'],
                            'utc': final_det['utc'],
                            'phase': prior_non_det['phase']}
                        # add the synthetic epoch to the singleband lightcurve
                        lc_filter.append(synth_epoch)
        
        # finally add the separated singleband lightcurves to the lightcurve directory of the object
        object['lightcurve']['raw_singlebands']['lsst-u'] = object_lc_u
        object['lightcurve']['features']['lsst-u'] = {}
        object['lightcurve']['raw_singlebands']['lsst-g'] = object_lc_g
        object['lightcurve']['features']['lsst-g'] = {}
        object['lightcurve']['raw_singlebands']['lsst-r'] = object_lc_r
        object['lightcurve']['features']['lsst-r'] = {}
        object['lightcurve']['raw_singlebands']['lsst-i'] = object_lc_i
        object['lightcurve']['features']['lsst-i'] = {}
        object['lightcurve']['raw_singlebands']['lsst-z'] = object_lc_z
        object['lightcurve']['features']['lsst-z'] = {}
        object['lightcurve']['raw_singlebands']['lsst-y'] = object_lc_y
        object['lightcurve']['features']['lsst-y'] = {}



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
                templates[spec_type][template]['lightcurve']['features']['lsst-u'] = {}
            if len(template_lc_g) > 0:
                singleband_lc = [epoch for epoch in template_lc_g]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-g'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['lsst-g'] = {}
            if len(template_lc_r) > 0:
                singleband_lc = [epoch for epoch in template_lc_r]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-r'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['lsst-r'] = {}
            if len(template_lc_i) > 0:
                singleband_lc = [epoch for epoch in template_lc_i]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-i'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['lsst-i'] = {}
            if len(template_lc_z) > 0:
                singleband_lc = [epoch for epoch in template_lc_z]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-z'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['lsst-z'] = {}
            if len(template_lc_y) > 0:
                singleband_lc = [epoch for epoch in template_lc_y]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['lsst-y'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['lsst-y'] = {}
            if len(template_lc_w) > 0:
                singleband_lc = [epoch for epoch in template_lc_w]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['ps-w'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['ps-w'] = {}
            if len(template_lc_c) > 0:
                singleband_lc = [epoch for epoch in template_lc_c]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['atlas-c'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['atlas-c'] = {}
            if len(template_lc_o) > 0:
                singleband_lc = [epoch for epoch in template_lc_o]
                xData = [epoch['phase'] for epoch in singleband_lc]
                yData = [epoch['magpsf'] for epoch in singleband_lc]
                templates[spec_type][template]['lightcurve']['model_singlebands']['atlas-o'] = [xData,yData]
                templates[spec_type][template]['lightcurve']['features']['atlas-o'] = {}

    return objectset, templates



def binLightCurves(objectset,logger):

    # iterate through each object in the dataset
    for object in objectset:
        
        # iterate through the different filter singleband lightcurves
        for filter in object['lightcurve']['raw_singlebands']:

            # grab the single band lightcurve for the filter in iteration
            singleband_lc = [epoch for epoch in object['lightcurve']['raw_singlebands'][filter] if 'candid' in epoch]

            # if there is more than one epoch in the lightcurve perform the binning sequence
            stacked_bins = [] 
            if len(singleband_lc) > 1:
                
                # define the MJD binning size as 0.125 days (3 hours)
                binesize_thold = 0.125

                # list out all the mjds in the lightcurve and define bin edges
                all_mjds_lsit = [epoch['mjd'] for epoch in singleband_lc]               
                for base_mjd in list(all_mjds_lsit):
                    for check_mjd in list(all_mjds_lsit):
                        if 0 < check_mjd - base_mjd < binesize_thold:
                            all_mjds_lsit.remove(check_mjd)
                
                # bin the detections keyed on the binning mjds
                binned_detections = {}
                for mjd in all_mjds_lsit:
                    binned_mjd_dets = []
                    for detection in singleband_lc:
                        if 0 <= detection['mjd'] - mjd < 0.125:
                            binned_mjd_dets.append(detection)
                    binned_detections[mjd] = binned_mjd_dets
                
                # get the list of detections for each bin and flux stack them
                for bin_mjd, bin_detections in binned_detections.items():
                    # create stacked versions of the detection dictionary
                    stacked_mjd = float(sum(key['mjd'] for key in bin_detections)) / len(bin_detections)
                    stacked_phs = float(sum(key['phase'] for key in bin_detections)) / len(bin_detections)
                    stacked_snc = float(sum(key['since_now'] for key in bin_detections)) / len(bin_detections)
                    stacked_fid = float(sum(key['fid'] for key in bin_detections)) / len(bin_detections)
                    stacked_jd = float(sum(key['jd'] for key in bin_detections)) / len(bin_detections)
                    stacked_ra = float(sum(key['ra'] for key in bin_detections)) / len(bin_detections)
                    stacked_dec = float(sum(key['dec'] for key in bin_detections)) / len(bin_detections)
                    stacked_nid = float(sum(key['nid'] for key in bin_detections)) / len(bin_detections)

                    stacked_bin = {}
                    sum_weighted_flux = 0
                    sum_weights = 0
                    for det in bin_detections:
                        # turn magnitudes into microjansky flux for stacking
                        uJy = 10**((det['magpsf'] - 23.9) / -2.5)
                        duJy = uJy * det['sigmapsf']
                        # find the sum of the weighted flux and sum of the weights in the bin
                        weight = 1.0 / (duJy**2)
                        weighted_flux = uJy * weight
                        sum_weighted_flux += weighted_flux
                        sum_weights += weight
                    # find the weighted mean flux
                    mean_flux = sum_weighted_flux / sum_weights
                    # find the the error on the weighted mean flux
                    mean_dlux = (1.0 / sum_weights)**0.5
                    # turn stacked flux back into magnitudes
                    mean_mag = -2.5 * m.log10(mean_flux) + 23.9
                    mean_dmag = mean_dlux/mean_flux

                    # create a candidate dictonary for the stacked magnitude
                    stacked_bin = {
                        'candid': 'stacked',
                        'jd':stacked_jd,
                        'ra': stacked_ra,
                        'dec': stacked_dec,
                        'fid':stacked_fid,
                        'nid':stacked_nid,
                        'magpsf':mean_mag,
                        'sigmapsf':mean_dmag,
                        'magnr': None,
                        'sigmagnr': None,
                        'magzpsci': None,
                        'isdiffpos':'t',
                        'ssdistnr':None,
                        'ssnamenr': None,
                        'drb': None,
                        'mjd':stacked_mjd,
                        'since_now':stacked_snc,
                        'utc':datetime.now(),
                        'phase':stacked_phs
                    }
                    stacked_bins.append(stacked_bin)

                # reset the singleband lightcurve to the stacked version
                object['lightcurve']['raw_singlebands'][filter] = stacked_bins
            
            # else set the singleband lightcurve to the extracted version without the non detections
            else:
                object['lightcurve']['raw_singlebands'][filter] = singleband_lc

    return objectset



def polyCurveFitting(xData, yData, yDataErr, logger, objectId):
    
    # define weights of the fitting points as the inverse of the error in the input lightcurve magnitudes
    # but if the errors are all zero in value, standardise weights to 1.0
    if max(yDataErr) > 0.0:
        yDataErrSq = np.square(yDataErr)
        weights = np.reciprocal(yDataErrSq)
    else:
        weights = np.ones(len(yDataErr))
    
    # define the order of the polynomial fit using the number of epochs in the input lightcurve
    if len(xData) == 2:
        deg = 1
    elif len(xData) <= 4:
        deg = 2
    elif len(xData) <= 10:
        deg = 3
    else:
        deg = 4

    # fit an nth degree polynomial to the input lightcurve and obtain the coefficients of the fit
    # and obtain the uncertainties of the coefficients themselves 
    try:
        popt, pcov = np.polyfit(xData, yData, deg, w=weights, cov=True)
        # perr = np.sqrt(np.diag(pcov))
    except ValueError as err:
        #logger.warning(f'Unable to obtain polynomial covariance for: {objectId} -- ' + str(err))
        popt = np.polyfit(xData, yData, deg, w=weights, cov=False)

    # define timestep to be used in the generation of the phase of the output lightcurve
    # and then produce an array of phases between zero and max value of the phase of the input lightcurve + one extra timestep
    timestep = 0.01
    xMin = min(xData) - 0.06
    xMax = max(xData) + 0.06 + timestep
    xModel = np.arange(xMin, xMax, timestep)

    # create the polynomial function from the coefficients
    # and obtain the output lightcurve magnitudes based on polynomial function and input phases
    poly = np.poly1d(popt)
    yModel = poly(xModel)

    # prepare the confidence level of the lightcurve models
    yModel_err = errorModelling(xData, xModel, yData, yDataErr, yModel, timestep)

    # equal to an alternative form of the quadratic sum of the y-axis errors
    #yDataErr_sq = [i**2 for i in yDataErr]
    #yDataErr_squm = (sum(yDataErr_sq))**0.5
    #yDataErr_squmav = yDataErr_squm / (len(yDataErr))**0.5
    #yModel_err =  np.ones(len(yModel)) * yDataErr_squmav

    #Round the model values and change format into list.
    Xmod = xModel.round(2).tolist()
    Ymod = yModel.round(10).tolist()
    ERRmod = yModel_err.round(10).tolist()

    return Xmod, Ymod, ERRmod


def errorModelling(xData, xModel, yData, yDataErr, yModel, timestep):

    mag_diffs_lst = []
    for data_idx, data_phase in enumerate(xData):
        
        smallest_phase_diff=1
        for mod_idx, mod_phase in enumerate(xModel):

            phase_diff = abs(data_phase-mod_phase)
            if phase_diff < smallest_phase_diff:
                smallest_phase_diff = phase_diff
                match_mod_idx = mod_idx
                match_data_idx = data_idx

        mod_mag = yModel[match_mod_idx]
        data_mag = yData[match_data_idx]
        mod_magerr = abs(mod_mag-data_mag)

        mag_diffs_lst.append(mod_magerr)

    mag_diffs_lst_sq = [i**2 for i in mag_diffs_lst]
    mag_diffs_lst_sq_sum = sum(mag_diffs_lst_sq)
    yPolyfitErr = np.ones(len(yModel)) * (mag_diffs_lst_sq_sum / len(mag_diffs_lst))
    yModelErr = yPolyfitErr + min(yDataErr)


    
    return yModelErr