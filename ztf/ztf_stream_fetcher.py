import lasair
import properties
import json
from datetime import datetime
from alive_progress import alive_bar


def LasairStreamFetcher(logger, debug):
    # bookmark the alert-stream to prevent reingesting the enitre stream everytime Fastfinder is ran
    if debug == 1:
         # for debugging use the config below to create new bookmarks and force a reingest of the entire stream
        group_id = 'TempBookmark_' + datetime.now().strftime("%Y%m%d%H%M%S")
    else:
        # for production use the group_id in the properties file
        group_id = 'FastfinderBookmark'

    # this is the kafka consumer that we can pull alerts from
    consumer = lasair.lasair_consumer(properties.kafka_port, group_id, properties.topic_in)

    # the lasair client will be used for pulling all the info about the object from the database
    client = lasair.lasair_client(properties.token, endpoint=properties.endpoint)

    # limit to retruning 150 alerts in a single iteration
    # for debugging keep this limit lower at 15 alerts
    if debug == 1:
        max_alert = 15
    else:
        max_alert = 150
    n_alert_unq = 0
    n_alert_dup = 0
    objectsets = []
    with alive_bar(max_alert) as bar:
        while (n_alert_unq+n_alert_dup) < max_alert:
            # check each alert packet in turn
            msg = consumer.poll(timeout=30)
            if msg is None:
                logger.error(f'Failed to retirve the Stream:{properties.topic_in} from Lasiar Consumer on Port:{properties.kafka_port}. Connection timed out (30s).')
                break
            elif msg.error():
                logger.error(str(msg.error()))
                break
            else:
                # if the alert packet is good then write an "object set" to an internal list of object sets
                jmsg = json.loads(msg.value())
                if 'objectId' in jmsg:
                    # check if the object inside the current alert packet has already been seen from a previous alert packet
                    if any(jmsg['objectId'] in d['objectId'] for d in objectsets):
                        # if the object has already been seen then skip it over
                        n_alert_dup += 1
                    else:
                        # if object has not already been seen
                        # then query the Lasair database to grab the lightcurve
                        # and grab the physical and sherlock properties from the alert packet
                        objset = {}
                        objset['objectId'] = jmsg['objectId']
                        objset['objectData'] = {"ramean":jmsg['RA_DEG'], "decmean":jmsg['DEC_DEG'], "mjdmax":jmsg['LATEST_MJD']}
                        objset['sherlock'] = {"classification":jmsg['SHERLOCK_OBJECT_CLASSIFICATION'], "hostname":jmsg['SHERLOCK_HOST_NAME'], "hostz":jmsg['SHERLOCK_HOST_Z'], "hostphotz":jmsg['SHERLOCK_HOST_PHOT_Z'], "hostphotzerr":jmsg['SHERLOCK_HOST_PHOT_Z_ERR'], "hostdistance":jmsg['SHERLOCK_HOST_Z_DIST'], "hostdirectdistance":jmsg['SHERLOCK_HOST_DIRECT_DIST']}
                        objset['lightcurve'] = {
                            'raw_multibands': handleAlert(jmsg['objectId'], client, logger),
                            'raw_singlebands' : {},
                            'model_singlebands' : {},
                            'features' : {}
                        }
                        # finally add the "object set" to the internal list
                        objectsets.append(objset)
                        n_alert_unq += 1
            bar()

    logger.info(f"Read {n_alert_unq} unique alerts and {n_alert_dup} duplicated alerts.")
    return objectsets, client


# this function deals with an object ID once it is received from Lasair
def handleAlert(objectId, client, logger):
    # from the object ID, we can get all the info that Lasair has on the object in the alert packet
    try:
        objectInfo = client.objects([objectId])[0]
        candidateInfo = objectInfo['candidates']
    except Exception as err:
        logger.error(f'Unable to grab ligthcurve for: {objectId} -- ' + str(err))
    
    if not candidateInfo:
        return None
    return candidateInfo