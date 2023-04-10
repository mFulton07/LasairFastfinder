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

        if object['classification'] == 'FAST':
            fast_object_cntr += 1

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
            # post a notification to the Fastfinder Slack highlighting an annotation has been created for a list of objects
            # of which some have been classified as being fast evolving transients
            if debug == 0 and fast_object_cntr > 0:
                fastAlertSlack('STREAM', logger)

        except Exception as err:
            obj_id = object['objectId']
            logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    objects_annotated_csv = objects_annotated_csv.rstrip(', ')
    logger.info('INFO - Objects Annotated: ' + objects_annotated_csv)

    return



def LasairObjectWriter(objectset, LClient, logger, debug):

    object = objectset[0]
    obj_id = object['objectId']
    description = object['explanation']  + ' This object specific annotation has not resulted from an Alertstream ingest.'
    
    # Use the same Lasair client to write back annotations
    try:
        LClient.annotate(
            properties.topic_out,
            object['objectId'],
            object['classification'],
            properties.version,
            description,
            object['classdict'],
            ''                      #object['url']
        )
        logger.info(f'Annotation for object: {obj_id} posted.')
        # post a notification to the Fastfinder Slack highlighting an annotation has been created for a singular object
        if debug == 0:
            fastAlertSlack('OBJECT', logger)

    except Exception as err:
        logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    return


def fastAlertSlack(mode, logger):

    if mode == 'STREAM':
        url     = 'https://hooks.slack.com/services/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'
        payload = {"text": "A recent Fastfinder iteration has identified fast evolving transients. For more information visit: https://lasair-ztf.lsst.ac.uk/filters/124/."}
        headers = {"content-type": "application/json"}
        res = requests.post(url, json.dumps(payload))
    elif mode == 'OBJECT':
        url     = 'https://hooks.slack.com/services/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'
        payload = {"text": "A recent Fastfinder iteration has been ran for a singular object. For more information visit: https://lasair-ztf.lsst.ac.uk/filters/124/."}
        headers = {"content-type": "application/json"}
        res = requests.post(url, json.dumps(payload))

    if res.status_code == 200:
        logger.info(f'INFO - Slack notification successfully sent with response "{res.text}".')
    else:
        logger.info(f'ERROR - Slack notification unsuccessfully sent with response "{res.text}".')

    return