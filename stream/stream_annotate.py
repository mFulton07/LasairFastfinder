import lasair
import properties

################################################
# next we perform the science used for gennerating the annotations
def StreamAnnotator(alertstream):

    # the classification is just a dummy! Put in some real code here! 
    # note this is where Fastfinder would be called
    all_annotations = []
    for object in alertstream:
        
        # get the Object ID
        objectId = object['objectId']

        # count the number of lightcurve datapoints
        ncand = 0
        for cand in object['candidates']:
            if 'candid' in cand:
                ncand += 1
        
        # perform a silly classification based on the number of datapoints in the lightcurve
        if ncand == 1:
            classification = 'Unknown'
            explanation    = 'Only 1 datapoint in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 0, 'LRN score': 0, 'LBV score': 0, 'ILT score': 0, 'SNIa-x score': 0, 'SB SNII-b score': 0, 'US score': 0, 'Other score': 0}
        if ncand <= 5:
            classification = 'Nova'
            explanation    = 'More than 1 datapoint but no more than 5 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 90, 'KN score': 5, 'LRN score': 3, 'LBV score': 2, 'ILT score': 0, 'SNIa-x score': 0, 'SB SNII-b score': 0, 'US SN score': 0, 'Other score': 0}
        elif ncand <= 9:
            classification = 'KN'
            explanation    = 'More than 5 datapoints but no more than 9 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 25, 'KN score': 67, 'LRN score': 8, 'LBV score': 0, 'ILT score': 0, 'SNIa-x score': 0, 'SB SNII-b score': 0, 'US SN score': 0, 'Other score': 0}
        elif ncand <= 13:
            classification = 'LRN'
            explanation    = 'More than 9 datapoints but no more than 13 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 0, 'LRN score': 40, 'LBV score': 15, 'ILT score': 30, 'SNIa-x score': 15, 'SB SNII-b score': 0, 'US SN score': 0, 'Other score': 0}
        elif ncand <= 17:
            classification = 'LBV'
            explanation    = 'More than 13 datapoints but no more than 17 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 20, 'LRN score': 1, 'LBV score': 50, 'ILT score': 20, 'SNIa-x score': 9, 'SB SNII-b score': 0, 'US score': 0, 'Other score': 0}
        elif ncand <= 21:
            classification = 'ILT'
            explanation    = 'More than 17 datapoints but no more than 21 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 0, 'LRN score': 25, 'LBV score': 25, 'ILT score': 30, 'SNIa-x score': 20, 'SB SNII-b score': 0, 'US score': 0, 'Other score': 0}
        elif ncand <= 25:
            classification = 'SNIa-x'
            explanation    = 'More than 21 datapoints but no more than 25 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 5, 'LRN score': 10, 'LBV score': 5, 'ILT score': 25, 'SNIa-x score': 55, 'SB SNII-b score': 0, 'US score': 0, 'Other score': 0}
        elif ncand <= 29:
            classification = 'SB SNII-b'
            explanation    = 'More than 25 datapoints but no more than 29 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 5, 'LRN score': 0, 'LBV score': 0, 'ILT score': 0, 'SNIa-x score': 0, 'SB SNII-b score': 75, 'US score': 20, 'Other score': 0}
        elif ncand <= 33:
            classification = 'US SN'
            explanation    = 'More than 29 datapoints but no more than 33 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 0, 'LRN score': 0, 'LBV score': 0, 'ILT score': 0, 'SNIa-x score': 0, 'SB SNII-b score': 20, 'US score': 80, 'Other score': 0}
        else:
            classification = 'Other'
            explanation    = 'More than 33 datapoints in the lightcurve.'
            features       = ncand
            classdict      = {'Nova score': 0, 'KN score': 0, 'LRN score': 0, 'LBV score': 0, 'ILT score': 0, 'SNIa-x score': 5, 'SB SNII-b score': 5, 'US score': 5, 'Other score': 85}

        # annotate the data with the classification
        annotation = {
            "topic_out"         : properties.topic_out,
            "version"           : properties.version,
            "objectId"          : objectId,
            "classification"    : classification,
            "explanation"       : explanation,
            "features"          : features,
            "classdict"         : classdict,
            "url"               : 'https://www.qub.ac.uk/'
        }
        print(objectId, '-- annotated!')
        all_annotations.append(annotation)

    return all_annotations