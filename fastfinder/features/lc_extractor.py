import os
import numpy as np
from mocpy import MOC, WCS
from astropy import units as u
from astropy.coordinates import Angle, SkyCoord


def fastFeatureExtractor(objectset, logger):

    # load in the list of MOC files
    moc_files = [files for files in os.listdir('fastfinder/MOCs') if os.path.isfile(os.path.join('fastfinder/MOCs', files) ) ]
    MOCs = {}
    for filename in moc_files:
        moc_filebody = filename.replace('.fits','')
        MOCs[moc_filebody] = MOC.load(f'fastfinder/MOCs/'+filename, 'fits')
    
    # extract features from the objects in the list of objects
    for object in objectset:

        # Cosmological parameters
        c = 300000.0    # Speed of light in km/s
        Ho = 70.0       # Hubble constant in Km/s/Mpc
        Hoerr = 3.0    # Hubble constant uncertainty

        normz = object['sherlock']['hostz']
        diridst = object['sherlock']['hostdirectdistance']
        dirdisterr = (5/100) * diridst # 5% of the direct distance
        reddist = object['sherlock']['hostdistance']
        reddisterr = (5/100) * reddist # 5% of the redshift distance
        photz = object['sherlock']['hostphotz']
        photzerr = object['sherlock']['hostphotzerr']

        # Determine the distance modulus from the Sherlock distance or redshift
        if diridst != 0.0:
            dist_mod = 5*np.log10(diridst*1E6) - 5
            dist_mod_err = np.log(10)*(dirdisterr/diridst)
        elif reddist != 0.0:
            dist_mod = 5*np.log10(reddist*1E6) - 5
            dist_mod_err = np.log(10)*(reddisterr/reddist)
        elif photz != 0.0:
            photdist = ( (photz * c) / Ho)
            photdisterr = photdist * ( (photzerr/photz)**2 + (Hoerr/Ho)**2) ** 0.5
            dist_mod = 5*np.log10(photdist*1E6) - 5
            dist_mod_err = np.log(10)*(photdisterr/photdist)
        else:
            normz = ''
            photz = ''
            photzerr = ''
            dist_mod = ''
            dist_mod_err = ''
        object['objectData']['z'] = normz
        object['objectData']['photoZ'] = photz
        object['objectData']['dphotoZ'] = photzerr
        object['objectData']['m-M'] = dist_mod
        object['objectData']['dm-M'] = dist_mod_err

        # list the model singleband lightcurves
        object_lc_list = object['lightcurve']['model_singlebands']
        raw_lc_list = object['lightcurve']['raw_singlebands']
        bckup_lc_list = {}
        for filter, lst in raw_lc_list.items():
            if len(lst) > 0:
                bckup_lc_list[filter] = lst
  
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
            try:
                length_raw_g_band = len(bckup_lc_list['lsst-g'])
                length_raw_r_band = len(bckup_lc_list['lsst-r'])
                if length_raw_g_band == 1 and length_raw_r_band > 1:
                    g__r_val, g__r_err = extractLatestColour(bckup_lc_list['lsst-g'], object_lc_list['lsst-r'])
                    object['lightcurve']['features']['colours']['latest_g_minus_r_val'] = g__r_val
                    object['lightcurve']['features']['colours']['latest_g_minus_r_err'] = g__r_err
                elif length_raw_g_band > 1 and length_raw_r_band == 1:
                    g__r_val, g__r_err = extractLatestColour(object_lc_list['lsst-g'], bckup_lc_list['lsst-r'])
                    object['lightcurve']['features']['colours']['latest_g_minus_r_val'] = g__r_val
                    object['lightcurve']['features']['colours']['latest_g_minus_r_err'] = g__r_err
            except KeyError:
                object['lightcurve']['features']['colours']['latest_g_minus_r_val'] = 'unknown'
                object['lightcurve']['features']['colours']['latest_g_minus_r_err'] = 'unknown'
        
        # iterate through the TNS info for each object if it exists and extract the most useful info to stick into the features dictionary
        if bool(object['tns']):
            tns_dict = formatTNSinfo(object['tns'])
            object['lightcurve']['features']['tns'] = tns_dict
        else:
            object['lightcurve']['features']['tns'] = {}

        # check if the object is associated with the glactic plane or other major extragalactic bodies and stick into the features dictionary
        object['lightcurve']['features']['in-major-body'] = coincidesMajorMody(object['objectData'], MOCs)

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
    if len(bluefil) > 1:
        bluefil_phase = bluefil[0]
        bluefil_mags = bluefil[1]
        bluefil_errs = bluefil[2]
    else:
        bluefil = bluefil[0]
        bluefil_phase = [round(bluefil['phase'], 2)]
        bluefil_mags = [bluefil['magpsf']]
        bluefil_errs = [bluefil['sigmapsf']]

    if len(redfil) > 1:
        redfil_phase = redfil[0]
        redfil_mags = redfil[1]
        redfil_errs = redfil[2]
    else:
        redfil = redfil[0]
        redfil_phase = [round(redfil['phase'], 2)]
        redfil_mags = [redfil['magpsf']]
        redfil_errs = [redfil['sigmapsf']]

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
            try:
                red_phase_match_idx = redfil_phase.index(bluefil_max_phase)
                red_mag_val = redfil_mags[red_phase_match_idx]
                red_mag_err = redfil_errs[red_phase_match_idx]
            except ValueError:
                lowest_red_phase = redfil_phase[0]
                if lowest_red_phase - bluefil_max_phase <= 0.125:
                    red_mag_val = redfil_mags[0]
                    red_mag_err = redfil_errs[0]

        # else if phase diff is positive then the redder filter has the shortest phase coverage
        # colour will be measured at the latest red epoch
        elif phase_diff > 0:
            red_mag_val = redfil_mags[-1]
            red_mag_err = redfil_errs[-1]
            try:
                blue_phase_match_idx = bluefil_phase.index(redfil_max_phase)
                blue_mag_val = bluefil_mags[blue_phase_match_idx]
                blue_mag_err = bluefil_errs[blue_phase_match_idx]
            except ValueError:
                lowest_blue_phase = bluefil_phase[0]
                if lowest_blue_phase - redfil_max_phase <= 0.125:
                    blue_mag_val = bluefil_mags[0]
                    blue_mag_err = bluefil_errs[0]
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



def formatTNSinfo(tnsInfo):

    if 'type' in tnsInfo:
        objtype = tnsInfo['type']
    else:
        objtype = 'Unclassified'
    if 'z' in tnsInfo:
        objz = tnsInfo['z']
    else:
        objz = ''

    tnsdict = {
        "iauname"   : tnsInfo['tns_prefix'] + ' ' + tnsInfo['tns_name'],
        "spectype"  : objtype,
        "redshift"  : objz,
        "discsource": tnsInfo['source_group'],
        "discgroup" : tnsInfo['sender'],
        "discname"  : tnsInfo['disc_int_name'],
        "discdate"  : tnsInfo['disc_date'] + ' UTC',
        "urlname"   : tnsInfo['name'],
    }

    return tnsdict



def coincidesMajorMody(objectData, MOCs):

    in_major_body_dict={}
    # check if the object is inside the galactic plane and flag it
    c_icrs = SkyCoord(ra=objectData['ramean'], dec=objectData['decmean'], unit="deg", frame='icrs')
    if -12.5 < c_icrs.galactic.b.value < +12.5:
        in_major_body_dict['Galactic Plane'] = 'Y'
    else:
        in_major_body_dict['Galactic Plane'] = 'N'
    
    # next check if object is inside any of the major extragalactic bodies
    for MOCname, MOCarea in MOCs.items():

        lon = Angle(np.array([objectData['ramean']]), unit=u.deg)
        lat = Angle(np.array([objectData['decmean']]), unit=u.deg)
        inarea = MOCarea.contains_lonlat(lon=lon, lat=lat)[0]

        if inarea == True:
            in_major_body_dict[MOCname] = 'Y'
        else:
            in_major_body_dict[MOCname] = 'N'

    return in_major_body_dict