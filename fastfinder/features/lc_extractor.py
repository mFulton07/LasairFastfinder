import math as m
import numpy as np

def fastFeatureExtractor(objectset, logger):
    
    # extract features from the objects in the list of objects
    for object in objectset:

        # Cosmological parameters
        c = 300000.0    # Speed of light in km/s
        Ho = 70.0       # Hubble constant in Km/s/Mpc
        Hoerr = 3.0    # Hubble constant uncertainty

        diridst = object['sherlock']['hostdirectdistance']
        dirdisterr = 0.1
        reddist = object['sherlock']['hostdistance']
        reddisterr = 0.01
        photz = object['sherlock']['hostphotz']
        photzerr = object['sherlock']['hostphotzerr']

        # Determine the distance modulus from the Sherlock distance or redshift
        if diridst != 0.0:
            dist_mod = 5*m.log10(diridst*1E6) - 5
            dist_mod_err = 5 * (dirdisterr/diridst)
        elif reddist != 0.0:
            dist_mod = 5*m.log10(reddist*1E6) - 5
            dist_mod_err = 5 * (reddisterr/reddist)
        elif photz != 0.0:
            photdist = ( (photz * c) / Ho)
            photdisterr = photdist * ( (photzerr/photz)**2 + (Hoerr/Ho)**2) ** 0.5
            dist_mod = 5*m.log10(photdist*1E6) - 5
            dist_mod_err = 5 * (photdisterr/photdist)
        else:
            dist_mod = ''
            dist_mod_err = ''
        object['objectData']['m-M'] = dist_mod
        object['objectData']['dm-M'] = dist_mod_err

        # list the model singleband lightcurves
        object_lc_list = object['lightcurve']['model_singlebands']

        # iterate through each of the singleband lightcurves and extract lightcurve features
        for singleband, lightcurve in object_lc_list.items():
            
            if len(lightcurve) > 0:

                # calculate peak absolute brightness
                abs_mag, abs_mag_err = extractAbsoluteMag(lightcurve, dist_mod, dist_mod_err)
                object['lightcurve']['features'][singleband]['absolute_peak_mag_val'] = abs_mag
                object['lightcurve']['features'][singleband]['absolute_peak_mag_err'] = abs_mag_err

                # calculate overall incline rate from first epoch to peak
                incline_rate, incline_rate_err = extractGeneralRate(lightcurve, 'incline')
                object['lightcurve']['features'][singleband]['overall_incline_rate_val'] = incline_rate
                object['lightcurve']['features'][singleband]['overall_incline_rate_err'] = incline_rate_err

                # calculate overall delcine rate from peak to latest epoch
                decline_rate,  decline_rate_err = extractGeneralRate(lightcurve, 'decline')
                object['lightcurve']['features'][singleband]['overall_decline_rate_val'] = decline_rate
                object['lightcurve']['features'][singleband]['overall_decline_rate_err'] = decline_rate_err
        
        # iterate through multiple singleband lightcurves for the purpose of extracting colours
        object['lightcurve']['features']['colours'] = {}
        try:
            if object_lc_list['lsst-g'] and object_lc_list['lsst-r']:
                g__r_val, g__r_err = extractLatestColour(object_lc_list['lsst-g'], object_lc_list['lsst-r'])
                object['lightcurve']['features']['colours']['latest_g_minus_r_val'] = g__r_val
                object['lightcurve']['features']['colours']['latest_g_minus_r_err'] = g__r_err
        except KeyError:
            object['lightcurve']['features']['colours']['latest_g_minus_r_val'] = 'unknown'
            object['lightcurve']['features']['colours']['latest_g_minus_r_err'] = 'unknown'

        # commented out for ZTF as a z-filter will never exist. Reinstate when running for LSST.
        #try:
        #    if object_lc_list['lsst-r'] and object_lc_list['lsst-z']:
        #        r__z_val, r__z_err = extractLatestColour(object_lc_list['lsst-r'], object_lc_list['lsst-z'])
        #        object['lightcurve']['features']['colours']['latest_r_minus_z_val'] = r__z_val
        #        object['lightcurve']['features']['colours']['latest_r_minus_z_err'] = r__z_err
        #except KeyError:
        #    object['lightcurve']['features']['colours']['latest_r_minus_z_val'] = 'unknown'
        #    object['lightcurve']['features']['colours']['latest_r_minus_z_err'] = 'unknown'

    return objectset



def extractAbsoluteMag(lightcurve, dist_mod, dist_mod_err):

    # list out the data components
    mags = lightcurve[1]
    errs = lightcurve[2]

    # find the value of mag at maximum light
    peak_mag = min(mags)
    peak_idx = mags.index(peak_mag)
    peak_magerr = errs[peak_idx]

    # calculate peak mag if there is a distance modulus
    # elese set the peak mag to 'unknown'
    if dist_mod != '':
        absmag = round(peak_mag - dist_mod, 3)
        absmag_err = round(((peak_magerr**2) + (dist_mod_err**2))**0.5, 3)
    else:
        absmag = 'unknown'
        absmag_err = 'unknown'

    return absmag, absmag_err

                 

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
        dayspan_idx = -1
    dayspan_mag = mags[dayspan_idx]
    dayspan_phase = phase[dayspan_idx]
    dayspan_err = errs[dayspan_idx]

    # calculate incline/decline rate and error if applicable
    if peak_phase != dayspan_phase:
        dm = peak_mag - dayspan_mag
        dm_err = ((peak_err**2) + (dayspan_err**2))**0.5
        dt = peak_phase - dayspan_phase
        dmdt = abs(round(dm/dt, 3))
        dmdt_err = abs(round((dm_err / dm) * dmdt, 3))
        
    else:
        dmdt = 'unknown'
        dmdt_err = 'unknown'

    return dmdt, dmdt_err



def extractLatestColour(bluefil, redfil):

    # list out the data components
    bluefil_phase = bluefil[0]
    bluefil_mags = bluefil[1]
    bluefil_errs = bluefil[2]

    redfil_phase = redfil[0]
    redfil_mags = redfil[1]
    redfil_errs = redfil[2]

    # first check if the different colour models overlap at all
    colours_overlap = np.arange(max(bluefil_phase[0], redfil_phase[0]), min(bluefil_phase[-1], redfil_phase[-1])+0.1, 0.1).tolist()

    if len(colours_overlap) > 0:

        # determine which filter has shortage phase coverage
        # that filter will determine when the latest colour measurement if possible
        bluefil_max_phase = max(bluefil_phase)
        redfil_max_phase = max(redfil_phase)

        phase_diff = bluefil_max_phase-redfil_max_phase

        # if phase diff is negative then the bluer filter has the shortest phase coverage
        # colour will be measured at the latest blue epoch
        if phase_diff < 0:
            blue_mag_val = bluefil_mags[-1]
            blue_mag_err = bluefil_errs[-1]
            red_phase_match_idx = redfil_phase.index(bluefil_max_phase)
            red_mag_val = redfil_mags[red_phase_match_idx]
            red_mag_err = redfil_errs[red_phase_match_idx]
        # else if phase diff is positive then the redder filter has the shortest phase coverage
        # colour will be measured at the latest red epoch
        elif phase_diff > 0:
            red_mag_val = redfil_mags[-1]
            red_mag_err = redfil_errs[-1]
            blue_phase_match_idx = bluefil_phase.index(redfil_max_phase)
            blue_mag_val = bluefil_mags[blue_phase_match_idx]
            blue_mag_err = bluefil_errs[blue_phase_match_idx]
        # else both filters have the same phase coverage
        else:
            blue_mag_val = bluefil_mags[-1]
            blue_mag_err = bluefil_errs[-1]
            red_mag_val = redfil_mags[-1]
            red_mag_err = redfil_errs[-1]

        blue_minus_red_val = round(blue_mag_val - red_mag_val, 3)
        blue_minus_red_err = round(((blue_mag_err**2) + (red_mag_err**2))**0.5, 3)
    
    else:
        blue_minus_red_val = 'unknown'
        blue_minus_red_err = 'unknown'

    return blue_minus_red_val, blue_minus_red_err