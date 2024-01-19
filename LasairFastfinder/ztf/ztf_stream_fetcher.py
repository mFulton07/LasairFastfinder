import lasair
from .. import properties
import json
import time
from datetime import datetime
from alive_progress import alive_bar


def LasairStreamFetcher(logger, debug):
    # bookmark the alert-stream to prevent reingesting the enitre stream everytime Fastfinder is ran
    if debug == 1:
        # for debugging use the config below to create new bookmarks and force a reingest of the entire stream
        group_id = datetime.now().strftime("%Y%m%d%H%M%S")
    else:
        # for production use the group_id in the properties file
        group_id = 'FastfinderBookmark'
        #group_id = datetime.now().strftime("%Y%m%d%H%M%S")

    # this is the kafka consumer that we can pull alerts from
    consumer = lasair.lasair_consumer(properties.kafka_port, group_id, properties.topic_in)

    # the lasair client will be used for pulling all the info about the object from the database
    client = lasair.lasair_client(properties.token, endpoint=properties.endpoint)

    # limit to retruning 1000000 alerts in a single iteration
    # for debugging keep this limit lower at 400 alerts
    if debug == 1:
        max_alert = 400
    else:
        max_alert = 1000000
    n_alert_unq = 0
    n_alert_dup = 0
    objectsets = []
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
                    # grab the physical and sherlock properties from the stream filter
                    objset = {}
                    objset['objectId'] = jmsg['objectId']
                    objset['objectData'] = {"ramean":jmsg['RA_DEG'], "decmean":jmsg['DEC_DEG'], "mjdmax":jmsg['LATEST_MJD']}
                    objset['sherlock'] = {"classification":jmsg['SHERLOCK_OBJECT_CLASSIFICATION'], "hostname":jmsg['SHERLOCK_HOST_NAME'], "hostz":jmsg['SHERLOCK_HOST_Z'], "hostphotz":jmsg['SHERLOCK_HOST_PHOT_Z'], "hostphotzerr":jmsg['SHERLOCK_HOST_PHOT_Z_ERR'], "hostdistance":jmsg['SHERLOCK_HOST_Z_DIST'], "hostdirectdistance":jmsg['SHERLOCK_HOST_DIRECT_DIST']}
                    objset['tns'] = {}
                    objset['lightcurve'] = {
                        'raw_multibands': {},
                        #'raw_multibands': handleAlert(jmsg['objectId'], client, logger),
                        'raw_singlebands' : {},
                        'model_singlebands' : {},
                        'features' : {}
                    }
                    # finally add the "object set" to the internal list
                    objectsets.append(objset)
                    n_alert_unq += 1

    # make a list of all the object names in the object list
    objectnames_lst = [obj['objectId'] for obj in objectsets]
    objectnames_chunks = [objectnames_lst[x:x+200] for x in range(0, len(objectnames_lst), 200)]
    
    # grab the lightcurves and TNS information from the Lasair database for all these objects
    dbInfo = []
    with alive_bar(total=len(objectnames_chunks), title="Retriving Object Data From Database:", theme='smooth') as bar:
        for idx, chunk in enumerate(objectnames_chunks):
            bar.text(f"Working on batch #{idx+1}...")
            time.sleep(10)
            dbInfo.extend(handleAlert(chunk, client, logger))
            bar()

    # loop through the objects in the full objectset and Database return
    # and map the TNS infomration and JD sorted lightcurves to their repsective objects
    for object in objectsets:
        for dbRecord in dbInfo:
            if object['objectId'] == dbRecord['objectId']:
                object['tns'] = dbRecord['TNS']
                object['lightcurve']['raw_multibands'] = sorted(dbRecord['candidates'], key=lambda d: d['jd'])
                continue

    logger.info(f"Read alerts for {n_alert_unq} unique objects and {n_alert_dup} non-unique objects.")
    return objectsets, client


# this function deals with an object ID once it is received from Lasair
def handleAlert(objectIds, client, logger):
    # from the object ID, we can get all the info that Lasair has on the object in the alert packet
    try:
        objectInfo = client.objects(objectIds)
        #candidateInfo = objectInfo['candidates']
    except Exception as err:
        objectInfo = None
        logger.error(f'Unable to grab ligthcurves for object list -- ' + str(err))
        exit()
        
    return objectInfo
