import properties
import requests
import json
import properties

################################################
# finally write back the object annotations to Lasair
def LasairStreamWriter(alertsream, LClient, logger, debug):

    objects_annotated_csv = ""
    fast_objectset = []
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

            # write the object ID to a string to be used in logging
            # if the annotation writeup was successful check if the object annotated was classified as "Fast"
            objects_annotated_csv = objects_annotated_csv + "'" + object['objectId'] + "', "
            if object['classification'] == 'FAST':
                fast_objectset.append(object)

        except Exception as err:
            obj_id = object['objectId']
            logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    objects_annotated_csv = objects_annotated_csv.rstrip(', ')
    logger.info('INFO - Objects Annotated: ' + objects_annotated_csv)

    # Once all the objects have been processed check if more than one was classified as "Fast"
    # post a notification to the Fastfinder Slack highlighting annotations have been created for fast objects
    if debug == 0 and len(fast_objectset) > 0:
        fastAlertSlack('STREAM', logger, fast_objectset)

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
            fastAlertSlack('OBJECT', logger, object)

    except Exception as err:
        logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    return


def fastAlertSlack(mode, logger, objectset):

    
    if mode == 'STREAM':
        
        message = f'A recent Lasair-Fastfinder iteration has identified {len(objectset)} ZTF object(s) within the last 24 hours with a signature of rapid evolution in their lightcurve. Links to their webpages are listed below. For more information on all annotations produced during this iteration click <https://lasair-ztf.lsst.ac.uk/filters/124/run/|here>. For a list of all annotations produced in the last five days click <https://lasair-ztf.lsst.ac.uk/filters/916/run/|here>.\n\n'
        for object_rec in objectset:
            
            objectname  = object_rec['objectId']
            explanation = object_rec['explanation']
            if bool(object_rec['lightcurve']['features']['tns']):
                iauname = object_rec['lightcurve']['features']['tns']['iauname']
                urlname = object_rec['lightcurve']['features']['tns']['urlname']
                tnsurl  = f'<https://www.wis-tns.org/object/{urlname}|{iauname}>'
            else:
                tnsurl  = 'Unregistered'
            message += f'• <https://lasair-ztf.lsst.ac.uk/objects/{objectname}/|{objectname}> ({tnsurl}) -- {explanation}\n'
    
    elif mode == 'OBJECT':
        
        objectname = objectset['objectId']
        explanation = objectset['explanation']
        if bool(objectset['lightcurve']['features']['tns']):
            iauname = objectset['lightcurve']['features']['tns']['iauname']
            urlname = objectset['lightcurve']['features']['tns']['urlname']
            tnsurl  = f'<https://www.wis-tns.org/object/{urlname}|{iauname}>'
        else:
            tnsurl  = 'Unregistered'
        message = f"A Lasair-Fastfinder iteration has been forced for the ZTF object:\n• <https://lasair-ztf.lsst.ac.uk/objects/{objectname}/|{objectname}> ({tnsurl}) -- {explanation}\nFor more information on the annotation produced find it <https://lasair-ztf.lsst.ac.uk/filters/124/run/|here>."
    
    payload = {"text": message}
    res = requests.post(properties.slackbot_url, json.dumps(payload))
    if res.status_code == 200:
        logger.info(f'INFO - Slack notification successfully sent with response "{res.text}".')
    else:
        logger.info(f'ERROR - Slack notification unsuccessfully sent with response "{res.text}".')

    return