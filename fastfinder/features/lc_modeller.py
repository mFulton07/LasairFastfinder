import numpy

def modelLightcurves(alertstream, templates, logger):

    objects, templates = splitLightcurves(alertstream, templates, logger)

    return 0



def splitLightcurves(alertstream, templates, logger):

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
        # deep non-detection defined as having identical or better seeing than the first detection
        for lc_filter in [object_lc_g, object_lc_r]:

            if len(lc_filter) > 0:
                
                # finding the jd of the first detection in the single filter lightcurve
                first_det_idx = next((idx for idx, epoch in enumerate(lc_filter) if 'candid' in epoch), None)
                # if all epochs in the single filter lightcurve are non-detections then skip over filter
                if first_det_idx == None:
                    lc_filter = []
                    continue
                else:
                    first_det_jd = lc_filter[first_det_idx]['jd']
                    first_det_mag = lc_filter[first_det_idx]['magpsf']
                
                # make a list of all the non-detections that are deeper than and occur before the first detections
                # and get the JD of the latest non-detection
                # then estimate the JD of the explosion epoch
                non_dets = [epoch for epoch in lc_filter if 'candid' not in epoch and epoch['magpsf'] <= first_det_mag and epoch['jd'] < first_det_jd]
                last_non_det_jd = max(non_dets, key=lambda x:x['jd'])['jd']
                explosion_epoch_jd = last_non_det_jd + ((first_det_jd - last_non_det_jd) / 2)


                for epoch in lc_filter:
                    epoch['phase'] = epoch['jd'] - explosion_epoch_jd
                
        object['lightcurve']['raw-lc-g'] = object_lc_g
        object['lightcurve']['raw-lc-r'] = object_lc_r

    return alertstream