import fastfinder.thresholds as thr

def contrastFeatureThresholds(objectset, logger):

     # extract features from the objects in the list of objects
    for object in objectset:

        # list the model singleband lightcurves
        object_lc_features = object['lightcurve']['features']

        # grab the appropriate features for comparing against the Fastfinder thresholds
        if 'peak_oneday_decline_val' in object_lc_features['lsst-g']:
            gband_oneday_decline_val = object_lc_features['lsst-g']['peak_oneday_decline_val']
            gband_oneday_decline_err = object_lc_features['lsst-g']['peak_oneday_decline_err']
            if gband_oneday_decline_val != 'unknown':
                if gband_oneday_decline_val >= thr.peak_oneday_decline_g and gband_oneday_decline_err <= thr.peak_oneday_decline_g_err:
                    fast_g = 'Y'
                else:
                    fast_g = 'N'
            else:
                fast_g = 'U'
        
        if 'peak_oneday_decline_val' in object_lc_features['lsst-r']:
            rband_oneday_decline_val = object_lc_features['lsst-r']['peak_oneday_decline_val']
            rband_oneday_decline_err = object_lc_features['lsst-r']['peak_oneday_decline_err']
            if rband_oneday_decline_val != 'unknown':
                if rband_oneday_decline_val >= thr.peak_oneday_decline_r and rband_oneday_decline_err <= thr.peak_oneday_decline_r_err:
                    fast_r = 'Y'
                else:
                    fast_r = 'N'
            else:
                fast_r = 'U'
        
        # using the comparisons made label the object as "FAST" or "SLOW"
        if fast_g == 'Y' and fast_r == 'Y':
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast lightcurve evolution in both g-band and r-band.'
        elif (fast_g == 'Y' and fast_r == 'U') or (fast_g == 'U' and fast_r == 'Y'):
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast lightcurve evolution in either g-band or r-band.'
        else:
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow lightcurve evolution in either g-band or r-band.'
        object['classdict'] = object_lc_features

    return objectset