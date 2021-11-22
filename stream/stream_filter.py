
def LasairStreamFilter(alertstream, logger):

    # remove objects from the alertstream if the full lightcurve has more than 60 epochs (allowing for 4 epochs per night over 15 nights)
    for object in reversed(alertstream):
        if object['lightcurve']['count_all_candidates'] > 60:
            alertstream.remove(object)
   
    return alertstream