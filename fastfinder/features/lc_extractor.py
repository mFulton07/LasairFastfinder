import math as m

def featureExtractor(objectset, templates, logger):
    
    # extract features from the templates first
    for spec_type in templates:

        # iterate through each of the templates of the different spectral types
        for template in templates[spec_type]:

            # list the model singleband lightcurves
            template_lc_list = templates[spec_type][template]['lightcurve']['model_singlebands']

            # iterate through each of the singleband lightcurves and extract lightcurve features
            for singleband in template_lc_list:
                lightcurve = template_lc_list[singleband]

                # calculate delcine rate one day after maximum light
                decline_rate, decline_rate_err = extractDeclineRate('template', lightcurve, 1)
                templates[spec_type][template]['lightcurve']['features'][singleband]['peak_oneday_decline_val'] = decline_rate
                templates[spec_type][template]['lightcurve']['features'][singleband]['peak_oneday_decline_err'] = decline_rate_err
    

    # extract features from the objects in the list of objects
    for object in objectset:

        # list the model singleband lightcurves
        object_lc_list = object['lightcurve']['model_singlebands']

        # iterate through each of the singleband lightcurves and extract lightcurve features
        for singleband in object_lc_list:
            lightcurve = object_lc_list[singleband]

            # calculate delcine rate one day after maximum light
            decline_rate, decline_rate_err = extractDeclineRate('object', lightcurve, 1)
            object['lightcurve']['features'][singleband]['peak_oneday_decline_val'] = decline_rate
            object['lightcurve']['features'][singleband]['peak_oneday_decline_err'] = decline_rate_err

    return objectset, templates


def extractDeclineRate(type, lightcurve, dayspan):

    phase = lightcurve[0]
    mags = lightcurve[1]
    if type == 'object':
        errs = lightcurve[2]

    try:
        # find the values of mag and phase at maximum light
        peak_mag = min(mags)
        peak_idx = mags.index(peak_mag)
        peak_phase = phase[peak_idx]
        if type == 'object':
            peak_err = errs[peak_idx]
        else:
            peak_err = 0.0

        # find the values of the mag and phase at the desired dayspan after maximum light
        dayspan_phase = peak_phase + dayspan
        dayspan_idx = phase.index(dayspan_phase)
        dayspan_mag = mags[dayspan_idx]
        if type == 'object':
            dayspan_err = errs[dayspan_idx]
        else:
            dayspan_err = 0.0

        # calculate decline rate and error if applicable
        decline_rate = round((dayspan_mag - peak_mag) / dayspan,3)
        decline_rate_err = round((m.sqrt((peak_err**2) + (dayspan_err**2))) / dayspan,3)
    except:
        decline_rate = 'unknown'
        decline_rate_err = 'unknown'

    return decline_rate, decline_rate_err