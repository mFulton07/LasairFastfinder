
def LasairStreamFilter(alertstream, logger):

    obj_name_str = ''
    for object in reversed(alertstream):

        # list out the full lightcurve for the object
        full_lc = object['lightcurve']['raw_multibands']

        # first drop all detections where the diff is not positive
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['isdiffpos'] == 'f':
                full_lc.remove(datapoint)


        # next remove objects from the alertstream if 
        # 1. The full lightcurve has only one detection in each filter
        # 2. The full lightcurve has historical detections

        # reduce lightcurve to only detections for filtering process
        dets_lc = [epoch for epoch in full_lc if 'candid' in epoch]

        # filter stage 1
        fid1 = 0
        fid2 = 0
        for detection in dets_lc:
            if detection['fid'] == 1:
                fid1 += 1
            elif detection['fid'] == 2:
                fid2 += 1
        if fid1 < 2 and fid2 < 2:
            obj_name_str += object['objectId'] +' (<2dpt), '
            alertstream.remove(object)
            continue
        
        # filter stage 2
        #max_jd = max(dets_lc, key=lambda d: d['jd'])['jd']
        historical_dets_cnt = 0
        for detection in dets_lc:
            if detection['since_now'] < -30:
                historical_dets_cnt += 1
        if historical_dets_cnt > 3:
            obj_name_str += object['objectId'] +' (>30d), '
            alertstream.remove(object)
            continue

    # finally assign the cleaned lightcurve back to the object
    object['lightcurve']['raw_multibands'] = full_lc
    
    logger.info(f"{obj_name_str} - flagged for dumping!")
   
    return alertstream