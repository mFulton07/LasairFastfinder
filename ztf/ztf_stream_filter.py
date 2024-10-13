import os
from operator import itemgetter
import fastfinder.thresholds as thold

def LasairStreamFilter(alertstream, mjdclip, logger):

    obj_name_str = ''
    for object in reversed(alertstream):

        # list out the full lightcurve for the object
        # list out the individual filter ids
        full_lc = object['lightcurve']['raw_multibands']
        distnct_fids_list = list(set([epoch['fid'] for epoch in full_lc]))

        # clip the mjd range of the full lightcurve if provided in OBJECT mode
        if mjdclip is not None:
            for datapoint in reversed(full_lc):
                if datapoint['mjd'] >  mjdclip[1] or datapoint['mjd'] < mjdclip[0]:
                    full_lc.remove(datapoint)
            # if the entire lightcurve was clipped out raise an error
            if len(full_lc) == 0:
                logger.error("Error clipping lightcuvre. Lightcurve sits outside the specified MJD range.")
                os._exit(0)


        # first drop all detections where the diff is not positive
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['isdiffpos'] == 'f':
                full_lc.remove(datapoint)


        # next drop all detections with S/N less than 3-sigma
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['sigmapsf'] > 0.334:
                full_lc.remove(datapoint)


        # next drop all detections with a Real-Bogus score less than 0.7
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['drb'] is not None:
                if datapoint['drb'] < 0.70:
                    full_lc.remove(datapoint)
        
        
        # next drop all data for a filter if there are no real detections for that filter
        for fid_val in reversed(distnct_fids_list):
            fid_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == fid_val]
            if len(fid_dets_lc) == 0:
                for datapoint in reversed(full_lc):
                    if datapoint['fid'] == fid_val:
                        full_lc.remove(datapoint)
                distnct_fids_list.remove(fid_val)

        
        # next drop all non-detections if the non-detection are between real detections
        full_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch] 
        nondet_low_jd = full_dets_lc[0]['jd'] + 0.125
        nondet_top_jd = full_dets_lc[-1]['jd'] - 0.125
        for datapoint in reversed(full_lc):
            if nondet_low_jd < datapoint['jd'] < nondet_top_jd and 'candid' not in datapoint:
                full_lc.remove(datapoint)
        

        # next drop all non-detections for a filter if the non-detections are +/- 7 days from the real detection extremities
        detdays_away_limt = 7.125
        for fid_val in distnct_fids_list:
            fid_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == fid_val]
            first_det_jd = fid_dets_lc[0]['jd'] - detdays_away_limt
            final_det_jd = fid_dets_lc[-1]['jd'] + detdays_away_limt
            for datapoint in reversed(full_lc):
                if datapoint['fid'] == fid_val:
                    if datapoint['jd'] < first_det_jd:
                        full_lc.remove(datapoint)
                    elif datapoint['jd'] > final_det_jd:
                        full_lc.remove(datapoint)
        

        # next drop all non-detections for a filter if the non-detection difference limits are shallower than the Fastfinder rates thresholds
        for fid_val in distnct_fids_list:
            
            fid_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == fid_val]
            first_det = fid_dets_lc[0]
            
            for datapoint in reversed(full_lc):
                if datapoint['fid'] == fid_val:
                    if datapoint['jd'] < first_det['jd']:

                        time_diff = first_det['jd'] - datapoint['jd']
                        mag_lim = first_det['magpsf'] + (time_diff * 1.1 * thold.incline_thold)
                        if datapoint['magpsf'] < mag_lim:
                            full_lc.remove(datapoint)
                        else:
                            first_det = datapoint
            
            full_lc.reverse()
            fid_dets_lc = [epoch for epoch in full_lc if 'candid' in epoch and epoch['fid'] == fid_val]
            final_det = fid_dets_lc[0]
            
            for datapoint in reversed(full_lc):
                if datapoint['fid'] == fid_val:
                    if datapoint['jd'] > final_det['jd']:

                        time_diff = datapoint['jd'] - final_det['jd']
                        mag_lim = final_det['magpsf'] + (time_diff * 1.1 * thold.decline_thold)
                        if datapoint['magpsf'] < mag_lim:
                            full_lc.remove(datapoint)
                        else:
                            final_det = datapoint
            
            full_lc.reverse()

        

        # finally assign the cleaned lightcurve sorted by JD back to the object
        sorted_full_lc = sorted(full_lc, key=itemgetter('jd')) 
        object['lightcurve']['raw_multibands'] = sorted_full_lc


        # now remove objects from the objectset if 
        # 1. The full lightcurve has only one epoch per filter present.
        # 2. The full lightcurve is more than three weeks long.

        # filter stage 1
        fid_count_dict = {}
        for fid_val in distnct_fids_list:
            fid_cntr = 0
            for detection in full_lc:
                if detection['fid'] == fid_val:
                    fid_cntr += 1
            fid_count_dict[fid_val] = fid_cntr        
        fid_check = {k:v for (k,v) in fid_count_dict.items() if v > 1}
        if len(fid_check) == 0:
            obj_name_str += object['objectId'] +' (<2dpt), '
            alertstream.remove(object)
            continue
        
        # filter stage 2
        dets_lc = [epoch for epoch in full_lc if 'candid' in epoch]
        final_det = dets_lc[0]['jd']
        first_det = dets_lc[-1]['jd']
        timespan = abs(final_det - first_det)
        if timespan > 21.5:
            obj_name_str += object['objectId'] +' (>21d), '
            alertstream.remove(object)
            continue
    
    if obj_name_str != '':
        logger.info(f"{obj_name_str} - flagged for dumping!")
    else:
        logger.info(f"No objects flagged for dumping!")
   
    return alertstream