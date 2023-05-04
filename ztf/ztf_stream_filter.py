import statistics as stats

def LasairStreamFilter(alertstream, logger):

    obj_name_str = ''
    for object in reversed(alertstream):

        # list out the full lightcurve for the object
        full_lc = object['lightcurve']['raw_multibands']

        # first drop all detections where the diff is not positive
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['isdiffpos'] == 'f':
                full_lc.remove(datapoint)



        # drop all detections with less than 3-sigma
        for datapoint in reversed(full_lc):
            if 'candid' in datapoint and datapoint['sigmapsf'] > 0.3:
                full_lc.remove(datapoint)
        
        
        
        # Distinguish the no detections from the non-detections and remove the no detections
        fid1_last_det = {'jd':0}
        fid2_last_det = {'jd':0}
        for datap in full_lc:
            
            if 'candid' in datap and datap['fid'] == 1:
               if datap['jd'] > fid1_last_det['jd']:
                    fid1_last_det = datap
            elif 'candid' in datap and datap['fid'] == 2:
                if datap['jd'] > fid2_last_det['jd']:
                    fid2_last_det = datap

        fid1_non_dets_after_fid1_last_det_lst = sorted([dp for dp in full_lc if 'candid' not in dp and dp['fid'] == 1 and dp['jd'] > fid1_last_det['jd']],  key=lambda d: d['jd'])
        fid2_dets_after_fid1_last_det_lst = sorted([dp for dp in full_lc if 'candid' in dp and dp['fid'] == 2 and dp['jd'] >= fid1_last_det['jd'] - 0.125],  key=lambda d: d['jd'])
        
        fid2_non_dets_after_fid2_last_det_lst = sorted([dp for dp in full_lc if 'candid' not in dp and dp['fid'] == 2 and dp['jd'] > fid2_last_det['jd']],  key=lambda d: d['jd'])
        fid1_dets_after_fid2_last_det_lst = sorted([dp for dp in full_lc if 'candid' in dp and dp['fid'] == 1 and dp['jd'] >= fid2_last_det['jd'] - 0.125],  key=lambda d: d['jd'])

        if len(fid1_non_dets_after_fid1_last_det_lst) > 0:
            fid1_non_dets_avrmag = stats.median([dp['magpsf'] for dp in fid1_non_dets_after_fid1_last_det_lst])
            fid2_dets_after_fid1_last_det_lst = [dp for dp in fid2_dets_after_fid1_last_det_lst if dp['magpsf'] < fid1_non_dets_avrmag - 0.75]

            if len(fid2_dets_after_fid1_last_det_lst) > 0:
                fid2_bright_dets_jdrange = fid2_dets_after_fid1_last_det_lst[-1]['jd'] - fid1_last_det['jd']
                if fid2_bright_dets_jdrange >= 1:
                    for datapoint in reversed(full_lc):
                        if 'candid' not in datapoint and datapoint['fid'] == 1 and datapoint['jd'] > fid1_last_det['jd']:
                            full_lc.remove(datapoint)
        
        if len(fid2_non_dets_after_fid2_last_det_lst) > 0:
            fid2_non_dets_avrmag = stats.median([dp['magpsf'] for dp in fid2_non_dets_after_fid2_last_det_lst])
            fid1_dets_after_fid2_last_det_lst = [dp for dp in fid1_dets_after_fid2_last_det_lst if dp['magpsf'] < fid2_non_dets_avrmag - 0.75]
        
            if len(fid1_dets_after_fid2_last_det_lst) > 0:
                fid1_bright_dets_jdrange = fid1_dets_after_fid2_last_det_lst[-1]['jd'] - fid2_last_det['jd']
                if fid1_bright_dets_jdrange >= 1:
                    for datapoint in reversed(full_lc):
                        if 'candid' not in datapoint and datapoint['fid'] == 2 and datapoint['jd'] > fid2_last_det['jd']:
                            full_lc.remove(datapoint)



        # next remove objects from the alertstream if 
        # 1. The full lightcurve has only one detection in each filter
        # 2. The full lightcurve has historical detections.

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
        final_det = dets_lc[0]['jd']
        first_det = dets_lc[-1]['jd']
        timespan = abs(final_det - first_det)
        if timespan > 21:
            obj_name_str += object['objectId'] +' (>21d), '
            alertstream.remove(object)
            continue

    # finally assign the cleaned lightcurve back to the object
    object['lightcurve']['raw_multibands'] = full_lc
    
    if obj_name_str != '':
        logger.info(f"{obj_name_str} - flagged for dumping!")
    else:
        logger.info(f"No objects flagged for dumping!")
   
    return alertstream