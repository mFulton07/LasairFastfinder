import fastfinder.thresholds as thold

def contrastFeatureThresholds(objectset, logger):

     # extract features from the objects in the list of objects
    for object in objectset:

        # list the model singleband lightcurves
        object_lc_features = object['lightcurve']['features']

        # grab the appropriate features for comparing against the Fastfinder thresholds
        if 'general_incline_rate_val' in object_lc_features['lsst-g']:
            model_incline_rate_g_val = object_lc_features['lsst-g']['general_incline_rate_val']
            model_incline_rate_g_err = object_lc_features['lsst-g']['general_incline_rate_err']
        else:
            model_incline_rate_g_val = ''
            model_incline_rate_g_err = ''

        if 'general_decline_rate_val' in object_lc_features['lsst-g']: 
            model_decline_rate_g_val = object_lc_features['lsst-g']['general_decline_rate_val']
            model_decline_rate_g_err = object_lc_features['lsst-g']['general_decline_rate_err']
        else:
            model_decline_rate_g_val = ''
            model_decline_rate_g_err = ''

        if 'general_incline_rate_val' in object_lc_features['lsst-r']:
            model_incline_rate_r_val = object_lc_features['lsst-r']['general_incline_rate_val']
            model_incline_rate_r_err = object_lc_features['lsst-r']['general_incline_rate_err']
        else:
            model_incline_rate_r_val = ''
            model_incline_rate_r_err = ''

        if 'general_decline_rate_val' in object_lc_features['lsst-r']: 
            model_decline_rate_r_val = object_lc_features['lsst-r']['general_decline_rate_val']
            model_decline_rate_r_err = object_lc_features['lsst-r']['general_decline_rate_err']
        else:
            model_decline_rate_r_val = ''
            model_decline_rate_r_err = ''
        
        # compare to the Fastfinder thresholds
        if model_incline_rate_g_val  == '':
            fast_rise_g = ''
        elif model_incline_rate_g_val == 'unknown':
            fast_rise_g = 'U'  
        else:
            if model_incline_rate_g_val >= thold.incline_rate_g_val and model_incline_rate_g_err <= thold.incline_rate_g_err:
                fast_rise_g = 'Y'
            else:
                fast_rise_g = 'N'

        if model_decline_rate_g_val  == '':
            fast_fade_g = ''
        elif model_decline_rate_g_val == 'unknown':
            fast_fade_g = 'U'  
        else:
            if model_decline_rate_g_val >= thold.decline_rate_g_val and model_decline_rate_g_err <= thold.decline_rate_g_err:
                fast_fade_g = 'Y'
            else:
                fast_fade_g = 'N'
        
        if model_incline_rate_r_val  == '':
            fast_rise_r = ''
        elif model_incline_rate_r_val == 'unknown':
            fast_rise_r = 'U'  
        else:
            if model_incline_rate_r_val >= thold.incline_rate_r_val and model_incline_rate_r_err <= thold.incline_rate_r_err:
                fast_rise_r = 'Y'
            else:
                fast_rise_r = 'N'

        if model_decline_rate_r_val  == '':
            fast_fade_r = ''
        elif model_decline_rate_r_val == 'unknown':
            fast_fade_r = 'U'  
        else:
            if model_decline_rate_r_val >= thold.decline_rate_r_val and model_decline_rate_r_err <= thold.decline_rate_r_err:
                fast_fade_r = 'Y'
            else:
                fast_fade_r = 'N'

        # using the comparisons made label the object as fast or slow
        if fast_rise_g == 'Y' and fast_fade_g == 'Y' and fast_fade_r == 'Y' and fast_fade_r == 'Y':
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast rising and fading lightcurve in both g-band and r-band.'
        
        elif fast_rise_g == 'Y' and fast_rise_r == 'Y' and fast_fade_g in ['N','U'] and fast_fade_r in ['N','U']:
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast rising lightcurve in both g-band and r-band.'
        
        elif fast_fade_g == 'Y' and fast_fade_r == 'Y' and fast_rise_g in ['N','U'] and fast_rise_r in ['N','U']:
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast fading lightcurve in both g-band and r-band.'
        
        elif fast_rise_g == 'Y' and fast_rise_r in ['N','U'] and fast_fade_g in ['N','U'] and fast_fade_r in ['N','U']:
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast rising lightcurve in g-band but not in r-band.'
        
        elif fast_rise_g in ['N','U'] and fast_rise_r == 'Y' and fast_fade_g in ['N','U'] and fast_fade_r in ['N','U']:
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast rising lightcurve in r-band but not in g-band.'

        elif fast_fade_g == 'Y' and fast_fade_r in ['N','U'] and fast_rise_g in ['N','U'] and fast_rise_r in ['N','U']:
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast fading lightcurve in g-band but not in r-band.'
        
        elif fast_fade_g in ['N','U'] and fast_fade_r == 'Y' and fast_rise_g in ['N','U'] and fast_rise_r in ['N','U']:
            object['classification'] = 'FAST'
            object['explanation'] = 'Fast fading lightcurve in r-band but not in g-band.'
        
        elif fast_rise_g == 'N' and fast_fade_g == 'N' and fast_fade_r == 'N' and fast_fade_r == 'N':
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow rising and fading lightcurve in both g-band and r-band.'
        
        elif fast_rise_g == 'N' and fast_rise_r == 'N':
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow rising lightcurve in both g-band and r-band.'
        
        elif fast_fade_g == 'N' and fast_fade_g == 'N':
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow fading lightcurve in both g-band and r-band.'

        elif fast_rise_g == 'N' and fast_fade_g == 'N':
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow rising and fading lightcurve in g-band.'
        
        elif fast_rise_r == 'N' and fast_fade_r == 'N':
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow rising and fading lightcurve in r-band.'

        elif fast_rise_g == 'N' or fast_fade_g == 'N':
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow rising or fading lightcurve in g-band.'

        elif fast_rise_r == 'N' or fast_fade_r == 'N':
            object['classification'] = 'SLOW'
            object['explanation'] = 'Slow rising or fading lightcurve in r-band.'
        
        elif fast_rise_g == 'U' and fast_fade_g == 'U' and fast_fade_r == 'U' and fast_fade_r == 'U':
            object['classification'] = 'UNCLEAR'
            object['explanation'] = 'Not enough datapoints to determine lightcurve evolution.'
        
        object['classdict'] = object_lc_features

    return objectset