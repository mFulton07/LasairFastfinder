import lasair
import properties
import json
from datetime import datetime

################################################
# first we set up pulling the stream from Lasair
def LasairStreamFetcher():
    # use a new group_id each time
    # group_id is dervied from the current time, therefore will always be unique and forever increasing
    datetime_now = dt_string = datetime.now().strftime("%Y%m%d%H%M%S")
    group_id = 'g' + datetime_now

    # this corresponds to a query-stream from Lasair that extracts all extragalactic transients within 200 Mpc according to the Sherlock distances
    # see https://lasair-iris.roe.ac.uk/query/97/
    # and https://lasair-iris.roe.ac.uk/streams/lasair_144TransientsWithin200Mpc/
    topic_in = 'lasair_144TransientsWithin200Mpc'

    # this is the kafka consumer that we can suck alerts from
    consumer = lasair.lasair_consumer('kafka.lsst.ac.uk:9092', group_id, topic_in)

    # the lasair client will be used for pulling all the info about the object
    # Note: topic_out must be owned by the perso whose token this is
    # L = lasair.lasair_client(settings.token, endpoint='http://192.41.108.37:8080/api')
    # L = lasair.lasair_client(settings.token, endpoint='http://lasair-iris.roe.ac.uk/api')
    LClient = lasair.lasair_client(properties.token)

    # limit to retruning 1,000,000 alerts
    alertstream = []
    max_alert = 1000000
    n_alert = 0
    while n_alert < max_alert:
        # check each alert packet in turn
        msg = consumer.poll(timeout=30)
        if msg is None:
            break
        elif msg.error():
            print("ABORTING: A problem occured fetching alert packet! Error Msg -- " + str(msg.error()))
            break
        else:
            # if the alert packet is good write alert to a list
            jmsg = json.loads(msg.value())
            if 'OBJECT_ID' in jmsg:
                
                # check if alert is for a duplicat eobject
                if any(jmsg['OBJECT_ID'] in d['objectId'] for d in alertstream):
                    # if object has already been inlcuded, skip over
                    n_alert += 1
                else:
                    # if object has not been inlcuded, add it
                    objectInfo = handleAlert(jmsg['OBJECT_ID'], LClient)
                    alertstream.append(objectInfo)
                    n_alert += 1
    
    alertstream_sorted = sorted(alertstream, key=lambda d: d['objectId']) 

    print('*Read %d alerts*' % (n_alert))
    return alertstream_sorted, LClient


# this function deals with an alert once it is received from Lasair
def handleAlert(objectId, LClient):
    # from the object ID, we can get all the info that Lasair has on the object in the alert
    objectInfo = LClient.objects([objectId])[0]
    if not objectInfo:
        return None
    return objectInfo