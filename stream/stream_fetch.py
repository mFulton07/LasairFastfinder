import lasair
import properties
import json
from datetime import datetime

################################################
# first we set up pulling the stream from Lasair
def LasairStreamFetcher(logger):
    # use a new group_id each time
    # group_id is dervied from the current time, therefore will always be unique and forever increasing
    datetime_now = datetime.now().strftime("%Y%m%d%H%M%S")
    group_id = 'g' + datetime_now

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
    objectsets = []
    max_alert = 1000000
    n_alert_unq = 0
    n_alert_dup = 0
    while n_alert_unq < max_alert:
        # check each alert packet in turn
        msg = consumer.poll(timeout=30)
        if msg is None:
            break
        elif msg.error():
            logger.error('ERROR - ' + str(msg.error()))
            break
        else:
            # if the alert packet is good write "object set" to an internal list
            jmsg = json.loads(msg.value())
            if 'OBJECT_ID' in jmsg:
                # check if the object inside the current alert packet has already been added to the internal list from a previous alert packet
                if any(jmsg['OBJECT_ID'] in d['objectId'] for d in objectsets):
                    # if object is in the internal list then skip over
                    n_alert_dup += 1
                else:
                    # if object is not in the internal list
                    # then query the Lasair database to grab everything about that object
                    # and add the "object set" to the internal list
                    objectInfo = handleAlert(jmsg['OBJECT_ID'], LClient, logger)
                    objectsets.append(objectInfo)
                    n_alert_unq += 1
    objectsets_sorted = sorted(objectsets, key=lambda d: d['objectId']) 

    logger.info(f"INFO - Read {n_alert_unq} unique alerts and {n_alert_dup} duplicated alerts.")
    return objectsets_sorted, LClient


# this function deals with an object ID once it is received from Lasair
def handleAlert(objectId, LClient, logger):
    # from the object ID, we can get all the info that Lasair has on the object in the alert packet
    try:
        objectInfo = LClient.objects([objectId])[0]
    except Exception as err:
        logger.error(f'ERROR - Unable to load object: {objectId} -- ' + str(err))
    
    if not objectInfo:
        return None
    return objectInfo