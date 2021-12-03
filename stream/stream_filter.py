
def LasairStreamFilter(alertstream, logger):

    # remove objects from the alertstream if the full lightcurve is more than 30 days long
    obj_name_str = ''
    for object in reversed(alertstream):

        full_lc = [epoch for epoch in object['lightcurve']['candidates'] if 'candid' in epoch]

        max_jd = max(full_lc, key=lambda d: d['jd'])['jd']
        min_jd = min(full_lc, key=lambda d: d['jd'])['jd']

        if max_jd - min_jd > 30:
            obj_name_str += object['objectId'] +', '
            alertstream.remove(object)
    
    logger.info(f"{obj_name_str} - flagged for dumping!")
   
    return alertstream