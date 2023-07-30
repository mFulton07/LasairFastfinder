import properties
import requests
import json
import lasair

################################################
# finally write back the object annotations to Lasair
def LasairStreamWriter(alertsream, LClient, logger, debug):

    objects_annotated_csv = ""
    fast_object_cntr = 0
    for object in alertsream:

        # Use the same Lasair client to write back annotations
        try:
            LClient.annotate(
                properties.topic_out,
                object['objectId'],
                object['classification'],
                properties.version,
                object['explanation'],
                object['classdict'],
                ''                      #object['url']
            )
            objects_annotated_csv = objects_annotated_csv + "'" + object['objectId'] + "', "

            # if the annotation writeup was successful check if the object annotated was classified as "Fast"
            if object['classification'] == 'FAST':
                fast_object_cntr += 1

        except Exception as err:
            obj_id = object['objectId']
            logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    objects_annotated_csv = objects_annotated_csv.rstrip(', ')
    logger.info('INFO - Objects Annotated: ' + objects_annotated_csv)

    # Once all the objects have been processed check if more than one was classified as "Fast"
    # post a notification to the Fastfinder Slack highlighting annotations have been created for multiple objects
    # of which some have been classified as being fast evolving transients
    if debug == 0 and fast_object_cntr > 0:
        fastAlertSlack('STREAM', logger, fast_object_cntr)

    return



def LasairObjectWriter(objectset, LClient, logger, debug):

    object = objectset[0]
    obj_id = object['objectId']
    #description = object['explanation']  + ' This object specific annotation has not resulted from an Alertstream ingest.'
    
    # Use the same Lasair client to write back annotations
    try:
        LClient.annotate(
            properties.topic_out,
            object['objectId'],
            object['classification'],
            properties.version,
            object['explanation'],
            object['classdict'],
            ''                      #object['url']
        )
        logger.info(f'Annotation for object: {obj_id} posted.')
        # post a notification to the Fastfinder Slack highlighting an annotation has been created for a singular object
        if debug == 0:
            fastAlertSlack('OBJECT', logger, obj_id)

    except Exception as err:
        logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    return


def fastAlertSlack(mode, logger, objid):

    if mode == 'STREAM':
        url     = 'https://hooks.slack.com/services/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'
        payload = {"text": f"A recent Fastfinder iteration has identified {objid} object(s) with a signature of rapid evolution in their lightcurve. For more information on the annotations produced visit: https://lasair-ztf.lsst.ac.uk/filters/124/run/."}
        headers = {"content-type": "application/json"}
        res = requests.post(url, json.dumps(payload))
    elif mode == 'OBJECT':
        url     = 'https://hooks.slack.com/services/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'
        payload = {"text": f"A recent Fastfinder iteration has occured for https://lasair-ztf.lsst.ac.uk/objects/{objid}/. For more information on the annotation produced visit: https://lasair-ztf.lsst.ac.uk/filters/124/run/."}
        headers = {"content-type": "application/json"}
        res = requests.post(url, json.dumps(payload))

    if res.status_code == 200:
        logger.info(f'INFO - Slack notification successfully sent with response "{res.text}".')
    else:
        logger.info(f'ERROR - Slack notification unsuccessfully sent with response "{res.text}".')

    return