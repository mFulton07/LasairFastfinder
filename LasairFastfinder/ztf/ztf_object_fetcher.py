import lasair
from .. import properties


def LasairObjectFetcher(objid, logger):
    # the lasair client will be used for pulling all the info about the object
    # L = lasair.lasair_client(settings.token, endpoint='http://192.41.108.37:8080/api')
    # L = lasair.lasair_client(settings.token, endpoint='http://lasair-ztf.lsst.ac.uk/api')
    LClient = lasair.lasair_client(properties.token)
         
    # using the object ID, we can get all the info that Lasair has on the object
    try:
        objectInfo = LClient.objects([objid])[0]
    except Exception as err:
        logger.error(f'Unable to grab ligthcurve for: {objid} -- ' + str(err))
    
    # create the object dataset
    if not objectInfo:
        return None
    else:
        objectset = []
        objset = {}
        objset['objectId'] = objid
        objset['objectData'] = {"ramean":objectInfo['objectData']['ramean'], "decmean":objectInfo['objectData']['decmean'], "mjdmax":objectInfo['objectData']['jdmax'] - 2400000.5}
        objset['sherlock'] = {"classification":objectInfo['sherlock']['classification'], "hostname":objectInfo['sherlock']['catalogue_object_id'], "hostz":objectInfo['sherlock']['z'], "hostphotz":objectInfo['sherlock']['photoZ'], "hostphotzerr":objectInfo['sherlock']['photoZErr'], "hostdistance":objectInfo['sherlock']['distance'], "hostdirectdistance":objectInfo['sherlock']['direct_distance']}
        objset['tns'] = objectInfo['TNS']
        objset['lightcurve'] = {
                            'raw_multibands': sorted(objectInfo['candidates'], key=lambda d: d['jd']),
                            'raw_singlebands' : {},
                            'model_singlebands' : {},
                            'features' : {}
                        }
        # finally add the "object set" to the internal list
        objectset.append(objset)

        return objectset, LClient
