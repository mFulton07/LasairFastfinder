import fastfinder.thresholds as thold
import numpy as np

def contrastFeatureThresholds(objectset, logger):

     # extract features from the objects in the list of objects
    for object in objectset:

        # list the model singleband lightcurves
        object_lc_features = object['lightcurve']['features']

        # iterate through all the features computed and compile a list of comparisons for the fastfinder thresholds defined in thresholds.py
        fast_risers = []
        peak_mag_resembles = []
        fast_faders = []
        for lc_filter, lc_features in object_lc_features.items():

            # check the individual filter features first
            if lc_filter in ['lss-u','lsst-g','lsst-r','lsst-i','lsst-z','lsst-y']:
                if len(lc_features) > 0:

                    # check the absolute mag ranges first
                    if lc_features['absolute_peak_mag_val'] != 'unknown':

                        # create lists covering the range of mag values for the object and thresholds
                        object_peak_range = np.round(np.arange(round(lc_features['absolute_peak_mag_val'] - 0.67*lc_features['absolute_peak_mag_err'], 1), round(lc_features['absolute_peak_mag_val'] + 0.67*lc_features['absolute_peak_mag_err']+0.1, 1), 0.1).tolist(), 1).tolist()
                        slsn_mag_range = np.round(np.arange(thold.slsn_mag_lim_max, thold.slsn_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        sn_mag_range = np.round(np.arange(thold.sn_mag_lim_max, thold.sn_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        sb_mag_range = np.round(np.arange(thold.sb_mag_lim_max, thold.sb_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        us_mag_range = np.round(np.arange(thold.us_mag_lim_max, thold.us_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        kn_mag_range = np.round(np.arange(thold.kn_mag_lim_max, thold.kn_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        iax_mag_range = np.round(np.arange(thold.iax_mag_lim_max, thold.iax_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        lbv_mag_range = np.round(np.arange(thold.lbv_mag_lim_max, thold.lbv_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        ilrt_mag_range = np.round(np.arange(thold.ilrt_mag_lim_max, thold.ilrt_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        lrn_mag_range = np.round(np.arange(thold.lrn_mag_lim_max, thold.lrn_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()
                        nov_mag_range = np.round(np.arange(thold.nov_mag_lim_max, thold.nov_mag_lim_min+0.1, 0.1).tolist(), 1).tolist()

                        #check if any of the threshold lists overlap the object
                        slsn_overlap = np.arange(max(object_peak_range[0], slsn_mag_range[0]), min(object_peak_range[-1], slsn_mag_range[-1])+0.1, 0.1).tolist()
                        sn_overlap = np.arange(max(object_peak_range[0], sn_mag_range[0]), min(object_peak_range[-1], sn_mag_range[-1])+0.1, 0.1).tolist()
                        sb_overlap = np.arange(max(object_peak_range[0], sb_mag_range[0]), min(object_peak_range[-1], sb_mag_range[-1])+0.1, 0.1).tolist()
                        us_overlap = np.arange(max(object_peak_range[0], us_mag_range[0]), min(object_peak_range[-1], us_mag_range[-1])+0.1, 0.1).tolist()
                        kn_overlap = np.arange(max(object_peak_range[0], kn_mag_range[0]), min(object_peak_range[-1], kn_mag_range[-1])+0.1, 0.1).tolist()
                        iax_overlap = np.arange(max(object_peak_range[0], iax_mag_range[0]), min(object_peak_range[-1], iax_mag_range[-1])+0.1, 0.1).tolist()
                        lbv_overlap = np.arange(max(object_peak_range[0], lbv_mag_range[0]), min(object_peak_range[-1], lbv_mag_range[-1])+0.1, 0.1).tolist()
                        ilrt_overlap = np.arange(max(object_peak_range[0], ilrt_mag_range[0]), min(object_peak_range[-1], ilrt_mag_range[-1])+0.1, 0.1).tolist()
                        lrn_overlap = np.arange(max(object_peak_range[0], lrn_mag_range[0]), min(object_peak_range[-1], lrn_mag_range[-1])+0.1, 0.1).tolist()
                        nov_overlap = np.arange(max(object_peak_range[0], nov_mag_range[0]), min(object_peak_range[-1], nov_mag_range[-1])+0.1, 0.1).tolist()

                        # if an overlap exists write that transient class to the resembles list
                        if len(slsn_overlap) > 0:
                            peak_mag_resembles.append('SLSN')
                        if len(sn_overlap) > 0:
                            peak_mag_resembles.append('SN')
                        if len(sb_overlap) > 0:
                            peak_mag_resembles.append('Shock-Cooling')
                        if len(us_overlap) > 0:
                            peak_mag_resembles.append('Ultra-Stripped')
                        if len(iax_overlap) > 0:
                            peak_mag_resembles.append('Faint-Iax')
                        if len(kn_overlap) > 0:
                            peak_mag_resembles.append('KN')
                        if len(lbv_overlap) > 0:
                            peak_mag_resembles.append('LBV')
                        if len(ilrt_overlap) > 0:
                            peak_mag_resembles.append('ILRT')
                        if len(lrn_overlap) > 0:
                            peak_mag_resembles.append('LRN')
                        if len(nov_overlap) > 0:
                            peak_mag_resembles.append('Nova')
                    

                    # check the incline rate next
                    if lc_features['overall_incline_rate_val'] != 'unknown':  
                        # if the object incline rate is greater than threshold limit then append "Yes" to the fast risers list
                        # else append "No" to the fast risers list
                        rate = lc_features['overall_incline_rate_val']
                        error = lc_features['overall_incline_rate_err']
                        if rate-error >= thold.incline_rate:
                            fast_risers.append('Y')
                        else:
                            fast_risers.append('N')
                    

                    # check the decline rate next
                    if lc_features['overall_decline_rate_val'] != 'unknown':  
                        # if the object decline rate is greater than threshold limit then append "Yes" to the fast faders list
                        # else append "No" to the fast faders list
                        rate = lc_features['overall_decline_rate_val']
                        error = lc_features['overall_decline_rate_err']
                        if rate-error >= thold.decline_rate:
                            fast_faders.append('Y')
                        else:
                            fast_faders.append('N')


        # remove duplicates from lists
        fast_risers_lst = list(dict.fromkeys(fast_risers))
        fast_faders_lst = list(dict.fromkeys(fast_faders))
        peak_mag_resembles_lst = sorted(list(dict.fromkeys(peak_mag_resembles)))

        # Decision tree logic to classify the transient
        if 'Y' in fast_risers_lst and 'Y' in fast_faders_lst:
            object['classification'] = 'FAST'
            object['explanation'] = 'The transient has a fast rising and fast fading lightcurve in one or more filters.'
        elif 'Y' in fast_risers_lst:
            object['classification'] = 'FAST'
            object['explanation'] = 'The transient has a fast rising lightcurve in one or more filters.'
        elif 'Y' in fast_faders_lst:
            object['classification'] = 'FAST'
            object['explanation'] = 'The transient has a fast fading lightcurve in one or more filters.'
        elif 'N' in fast_risers_lst and 'N' in fast_faders_lst:
            object['classification'] = 'SLOW'
            object['explanation'] = 'The transient has a slow rising and slow fading lightcurve in one or more filters.'
        elif 'N' in fast_risers_lst:
            object['classification'] = 'SLOW'
            object['explanation'] = 'The transient has a slow rising lightcurve in one or more filters.'
        elif 'N' in fast_faders_lst:
            object['classification'] = 'SLOW'
            object['explanation'] = 'The transient has a slow fading lightcurve in one or more filters.'
        
        if len(peak_mag_resembles_lst) > 0:
            peak_mag_resembles_str = '"' + ', '.join(peak_mag_resembles_lst) + '"'
            object['explanation'] = object['explanation'] + f' The peak absolute magnitude lies within the {peak_mag_resembles_str} regime(s).'
        
        if object['lightcurve']['features']['colours']['latest_g_minus_r_val'] != 'unknown':
            colval = round(object['lightcurve']['features']['colours']['latest_g_minus_r_val'],2)
            colerr = round(object['lightcurve']['features']['colours']['latest_g_minus_r_err'],2)
            object['explanation'] = object['explanation'] + f' The latest colour prediction is g-r = {colval} +/- {colerr}.'
            
            if  object['objectData']['visualextinction'] > thold.lots_of_dust:
                dustval = round(object['objectData']['visualextinction'], 2)
                object['explanation'] = object['explanation'] + f' There is considerable dust reddening (Av = {dustval}) along the line of sight to the transient.'
        
        object['classdict'] = object_lc_features
                    
    return objectset