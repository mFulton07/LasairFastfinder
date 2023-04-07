import math as m

def fastFeatureExtractor(objectset, logger):
    
    # extract features from the objects in the list of objects
    for object in objectset:

        # list the model singleband lightcurves
        object_lc_list = object['lightcurve']['model_singlebands']

        # iterate through each of the singleband lightcurves and extract lightcurve features
        for singleband in object_lc_list:
            lightcurve = object_lc_list[singleband]
            if len(lightcurve) > 0:

                # calculate general incline rate from first epoch to peak
                incline_rate, incline_rate_err = extractGeneralRate(lightcurve, 'incline')
                object['lightcurve']['features'][singleband]['general_incline_rate_val'] = incline_rate
                object['lightcurve']['features'][singleband]['general_incline_rate_err'] = incline_rate_err

                # calculate general delcine rate from peak to latest epoch
                decline_rate, decline_rate_err = extractGeneralRate(lightcurve, 'decline')
                object['lightcurve']['features'][singleband]['general_decline_rate_val'] = decline_rate
                object['lightcurve']['features'][singleband]['general_decline_rate_err'] = decline_rate_err

    return objectset


def extractGeneralRate(lightcurve, rateform):

    # list out the data components
    phase = lightcurve[0]
    mags = lightcurve[1]
    errs = lightcurve[2]
    
    # find the values of mag and phase at maximum light
    peak_mag = min(mags)
    peak_idx = mags.index(peak_mag)
    peak_phase = phase[peak_idx]
    peak_err = errs[peak_idx]
    

    # find the values of the mag and phase before or after maximum light
    if rateform == 'incline':
        dayspan_idx = 0
    elif rateform == 'decline':
        dayspan_idx = len(mags) - 1
    dayspan_mag = mags[dayspan_idx]
    dayspan_phase = phase[dayspan_idx]
    dayspan_err = errs[dayspan_idx]

    # calculate incline/decline rate and error if applicable
    if dayspan_idx != peak_idx:
        dm = peak_mag - dayspan_mag
        dt = peak_phase - dayspan_phase
        dmdt = round(dm/dt, 3)
        dmdt_err = round(m.sqrt((peak_err**2) + (dayspan_err**2)) / dt, 3)
        # turn decline rate into a positive value
        if rateform == 'decline':
            dmdt * -1.0
    else:
        dmdt = 'unknown'
        dmdt_err = 'unknown'

    return dmdt, dmdt_err