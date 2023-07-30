import statistics as stats
import numpy as np

def LasairStreamFilter(alertstream, logger):

    obj_name_str = ''
    for object in reversed(alertstream):

        # list out the full lightcurve for the object
        full_lc = object['lightcurve']['raw_multibands']

        # first drop all detections where the diff is not positive
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['isdiffpos'] == 'f':
                full_lc.remove(datapoint)

        # next drop all detections with less than 3-sigma
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['sigmapsf'] > 0.35:
                full_lc.remove(datapoint)
        
        # next drop all detections with a Real-Bogus score less than 0.7
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['drb'] is not None:
                if datapoint['drb'] < 0.70:
                    full_lc.remove(datapoint)
        
        # next drop all non-detections for a filter if there are no real detections for that filter
        fid1_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 1]
        if len(fid1_dets_lc) == 0:
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 1:
                    full_lc.remove(datapoint)
        fid2_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 2]
        if len(fid2_dets_lc) == 0:
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 2:
                    full_lc.remove(datapoint)
        
        # next drop the same filter inside lightcurve "no detections"
        fid1_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 1]
        if len(fid1_dets_lc) > 1:
            fid1_dets_min_jd = fid1_dets_lc[0]['jd'] - 0.125
            fid1_dets_max_jd = fid1_dets_lc[-1]['jd'] + 0.125
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 1:
                    if fid1_dets_min_jd <= datapoint['jd'] <= fid1_dets_max_jd:
                        full_lc.remove(datapoint)
        fid2_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 2]
        if len(fid2_dets_lc) > 1:
            fid2_dets_min_jd = fid2_dets_lc[0]['jd'] - 0.125
            fid2_dets_max_jd = fid2_dets_lc[-1]['jd'] + 0.125
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 2:
                    if fid2_dets_min_jd <= datapoint['jd'] <= fid2_dets_max_jd:
                        full_lc.remove(datapoint)
        
        # next drop the different filter inside lightcurve "no detections"
        fid1_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 1]
        if len(fid1_dets_lc) > 1:
            fid1_dets_min_jd = fid1_dets_lc[0]['jd'] - 0.125
            fid1_dets_max_jd = fid1_dets_lc[-1]['jd'] + 0.125
            fid1_dets_avr_mag = np.mean([epoch['magpsf'] for epoch in fid1_dets_lc])
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 2:
                    if fid1_dets_min_jd <= datapoint['jd'] <= fid1_dets_max_jd and datapoint['magpsf'] - fid1_dets_avr_mag > 0.5:
                        full_lc.remove(datapoint)
        fid2_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 2]
        if len(fid2_dets_lc) > 1:
            fid2_dets_min_jd = fid2_dets_lc[0]['jd'] - 0.125
            fid2_dets_max_jd = fid2_dets_lc[-1]['jd'] + 0.125
            fid2_dets_avr_mag = np.mean([epoch['magpsf'] for epoch in fid2_dets_lc])
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 1:
                    if fid2_dets_min_jd <= datapoint['jd'] <= fid2_dets_max_jd and datapoint['magpsf'] - fid2_dets_avr_mag > 0.5:
                        full_lc.remove(datapoint)
        
        # next drop the same filter outside lightcurve "non detections"
        # dropping if more than five days away from real detections or not as deep as real detections
        dayspan = 5.125
        fid1_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 1]
        if len(fid1_dets_lc) > 0:
            fid1_dets_min_jd = fid1_dets_lc[0]['jd']
            fid1_dets_min_mag = fid1_dets_lc[0]['magpsf']
            fid1_dets_min_err = fid1_dets_lc[0]['sigmapsf']
            fid1_dets_max_jd = fid1_dets_lc[-1]['jd']
            fid1_dets_max_mag = fid1_dets_lc[-1]['magpsf']
            fid1_dets_max_err = fid1_dets_lc[-1]['sigmapsf']
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 1:
                    if  datapoint['jd'] < fid1_dets_min_jd-dayspan or (fid1_dets_min_jd-dayspan <= datapoint['jd'] <= fid1_dets_min_jd-0.125 and datapoint['magpsf'] < fid1_dets_min_mag+fid1_dets_min_err):
                        full_lc.remove(datapoint)
                    elif datapoint['jd'] > fid1_dets_max_jd+dayspan or (fid1_dets_max_jd+0.125 <= datapoint['jd'] <= fid1_dets_max_jd+dayspan and datapoint['magpsf'] < fid1_dets_max_mag+fid1_dets_max_err):
                        full_lc.remove(datapoint)
        fid2_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == 2]
        if len(fid2_dets_lc) > 0:    
            fid2_dets_min_jd = fid2_dets_lc[0]['jd']
            fid2_dets_min_mag = fid2_dets_lc[0]['magpsf']
            fid2_dets_min_err = fid2_dets_lc[0]['sigmapsf']
            fid2_dets_max_jd = fid2_dets_lc[-1]['jd']
            fid2_dets_max_mag = fid2_dets_lc[-1]['magpsf']
            fid2_dets_max_err = fid2_dets_lc[-1]['sigmapsf']
            for datapoint in reversed(full_lc):
                if 'candid' not in datapoint and datapoint['fid'] == 2:
                    if  datapoint['jd'] < fid2_dets_min_jd-dayspan or (fid2_dets_min_jd-dayspan <= datapoint['jd'] <= fid2_dets_min_jd-0.125 and datapoint['magpsf'] < fid2_dets_min_mag+fid2_dets_min_err):
                        full_lc.remove(datapoint)
                    elif datapoint['jd'] > fid2_dets_max_jd+dayspan or (fid2_dets_max_jd+0.125 <= datapoint['jd'] <= fid2_dets_max_jd+dayspan and datapoint['magpsf'] < fid2_dets_max_mag+fid2_dets_max_err):
                        full_lc.remove(datapoint)
        
        # finally assign the cleaned lightcurve back to the object
        object['lightcurve']['raw_multibands'] = full_lc


        # next remove objects from the objectset if 
        # 1. The full lightcurve has only one detection remaining.
        # 2. The full lightcurve is more than three weeks long.

        # reduce lightcurve to only detections for dumping process
        dets_lc = [epoch for epoch in full_lc if 'candid' in epoch]

        # filter stage 1
        fid1 = 0
        fid2 = 0
        for detection in full_lc:
            if detection['fid'] == 1:
                fid1 += 1
            elif detection['fid'] == 2:
                fid2 += 1
        if fid1 < 2 and fid2 < 2:
            obj_name_str += object['objectId'] +' (<2dpt), '
            alertstream.remove(object)
            continue
        
        # filter stage 2
        final_det = dets_lc[0]['jd']
        first_det = dets_lc[-1]['jd']
        timespan = abs(final_det - first_det)
        if timespan > 21:
            obj_name_str += object['objectId'] +' (>21d), '
            alertstream.remove(object)
            continue
    
    if obj_name_str != '':
        logger.info(f"{obj_name_str} - flagged for dumping!")
    else:
        logger.info(f"No objects flagged for dumping!")
   
    return alertstream