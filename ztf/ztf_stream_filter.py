
def LasairStreamFilter(alertstream, logger):

    # remove objects from the alertstream if 
    # 1. The full lightcurve is more than 30 days long
    # 2. The full lightcurve has only one detection
    obj_name_str = ''
    for object in reversed(alertstream):

        full_lc = [epoch for epoch in object['lightcurve']['raw_multibands'] if 'candid' in epoch and epoch['isdiffpos'] != 'f']

        if len(full_lc) < 2:
            obj_name_str += object['objectId'] +' (<2dpt), '
            alertstream.remove(object)
            continue

        max_jd = max(full_lc, key=lambda d: d['jd'])['jd']
        min_jd = min(full_lc, key=lambda d: d['jd'])['jd']

        if max_jd - min_jd > 30:
            obj_name_str += object['objectId'] +' (>30d), '
            alertstream.remove(object)
            continue
    
    logger.info(f"{obj_name_str} - flagged for dumping!")
   
    return alertstream