import lasair
import properties
import json
from datetime import datetime
from alive_progress import alive_bar


def LasairStreamFetcher(logger):
    # use a new group_id each time
    # group_id is dervied from the current time, therefore will always be unique and forever increasing
    datetime_now = datetime.now().strftime("%Y%m%d%H%M%S")
    group_id = 'g' + datetime_now
    #group_id = 'FastfinderBookmark'

    # this corresponds to a query-stream from Lasair that extracts all extragalactic transients within 200 Mpc according to the Sherlock distances
    # see https://lasair-iris.roe.ac.uk/query/97/
    # and https://lasair-iris.roe.ac.uk/streams/lasair_144TransientsWithin200Mpc/
    topic_in = 'lasair_144TransientsWithin200Mpc'

    # this is the kafka consumer that we can suck alerts from
    consumer = lasair.lasair_consumer('kafka.lsst.ac.uk:9092', group_id, topic_in)

    # the lasair client will be used for pulling all the info about the object
    # L = lasair.lasair_client(settings.token, endpoint='http://192.41.108.37:8080/api')
    # L = lasair.lasair_client(settings.token, endpoint='http://lasair-iris.roe.ac.uk/api')
    LClient = lasair.lasair_client(properties.token)

    # limit to retruning 1,000,000 alerts
    # for testing keep this limit lower at 10 alerts
    objectsets = []
    max_alert = 10
    n_alert_unq = 0
    n_alert_dup = 0
    with alive_bar(max_alert) as bar:
        while n_alert_unq < max_alert:
            # check each alert packet in turn
            msg = consumer.poll(timeout=30)
            if msg is None:
                break
            elif msg.error():
                logger.error(str(msg.error()))
                break
            else:
                # if the alert packet is good then write an "object set" to an internal list of object sets
                jmsg = json.loads(msg.value())
                if 'OBJECT_ID' in jmsg:
                    # check if the object inside the current alert packet has already been seen from a previous alert packet
                    if any(jmsg['OBJECT_ID'] in d['objectId'] for d in objectsets):
                        # if the object has already been seen then skip it over
                        n_alert_dup += 1
                    else:
                        # if object has not already been seen
                        # then query the Lasair database to grab the lightcurve
                        # and grab the physical and sherlock properties from the alert packet
                        objset = {}
                        objset['objectId'] = jmsg['OBJECT_ID']
                        objset['objectData'] = {"ramean":jmsg['RA_DEG'], "decmean":jmsg['DEC_DEG'], "mjdmax":jmsg['LATEST_MJD']}
                        objset['sherlock'] = {"classification":jmsg['SHERLOCK_OBJECT_CLASSIFICATION'], "hostname":jmsg['SHERLOCK_HOST_NAME'], "hostz":jmsg['SHERLOCK_HOST_Z'], "hostphotz":jmsg['SHERLOCK_HOST_PHOT_Z'], "hostphotzerr":jmsg['SHERLOCK_HOST_PHOT_Z_ERR'], "hostdistance":jmsg['SHERLOCK_HOST_Z_DIST'], "hostdirectdistance":jmsg['SHERLOCK_HOST_DIRECT_DIST']}
                        objset['lightcurve'] = handleAlert(jmsg['OBJECT_ID'], LClient, logger)
                        objset['lightcurve']['raw_singlebands'] = {}
                        objset['lightcurve']['model_singlebands'] = {}
                        objset['features'] = []
                        # finally add the "object set" to the internal list
                        objectsets.append(objset)
                        n_alert_unq += 1
            bar()

    logger.info(f"Read {n_alert_unq} unique alerts and {n_alert_dup} duplicated alerts.")
    return objectsets, LClient


# this function deals with an object ID once it is received from Lasair
def handleAlert(objectId, LClient, logger):
    # from the object ID, we can get all the info that Lasair has on the object in the alert packet
    try:
        candidateInfo = LClient.objects([objectId])[0]
    except Exception as err:
        logger.error(f'Unable to grab ligthcurve for: {objectId} -- ' + str(err))
    
    if not candidateInfo:
        return None
    return candidateInfo