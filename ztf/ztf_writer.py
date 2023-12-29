import properties
import requests
import json
import properties
import time
from slack_sdk import WebClient
client = WebClient(properties.slackbot_token)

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
            if 'FAST' in object['classification']:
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

    plotUrls = ''

    if mode == 'STREAM':
        
        message = f'A recent iteration has identified {len(objectset)} ZTF object(s) within the last 24 hours with a signature of rapid evolution. Links to their webpages are listed below. For more information on all annotations produced during this iteration visit Lasair <https://lasair-ztf.lsst.ac.uk/filters/124/run/|here>. For a list of all annotations produced in the last 5 days visit Lasair <https://lasair-ztf.lsst.ac.uk/filters/916/run/|here>. Note that objects whose features are inferred from the fitted models have been labelled accordingly in their classifications.\n\n'
             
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

            upload_text_file = client.files_upload_v2(
                        title=f"Lightcurves:",
                        file=f"fastfinder/outputs/{objectname}.png",
                        initial_comment="Here are the plots:",
            )
            plotUrls = plotUrls + ' ' + upload_text_file["file"]["permalink"]
    
    
    
    elif mode == 'OBJECT':
        
        message = f"A recent iteration has been performed for a singluar ZTF object. See below. For more information on the annotation produced visit Lasair <https://lasair-ztf.lsst.ac.uk/filters/124/run/|here>.\n\n"
    
        objectname = objectset['objectId']
        explanation = objectset['explanation']
        if bool(objectset['lightcurve']['features']['tns']):
            iauname = objectset['lightcurve']['features']['tns']['iauname']
            urlname = objectset['lightcurve']['features']['tns']['urlname']
            tnsurl  = f'<https://www.wis-tns.org/object/{urlname}|{iauname}>'
        else:
            tnsurl  = 'Unregistered'
        message += f'• <https://lasair-ztf.lsst.ac.uk/objects/{objectname}/|{objectname}> ({tnsurl}) -- {explanation}\n'

        upload_text_file = client.files_upload_v2(
                        title=f"Lightcurves:",
                        file=f"fastfinder/outputs/{objectname}.png",
                        initial_comment="Here are the plots:",
        )
        plotUrls = plotUrls + ' ' + upload_text_file["file"]["permalink"]
        
    
    payload = {"text": message}
    res = requests.post(properties.slackbot_url, json.dumps(payload))
    # pausing so Slack will post a notification before sending another one
    time.sleep(3)
    
    
    response = client.chat_postMessage(
        text=f"Measured Vs. Modelled Lightcurves: {plotUrls}",
        channel='alerts',
        blocks=[
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "Measured Vs. Modelled Lightcurves:"
                }
            }
        ]
    )
    txt = 'ok: ' + str(response['ok'])
    time.sleep(3)
    
    
    if res.status_code == 200 and response.status_code == 200:
        logger.info(f'INFO - Slack notification successfully sent with responses:  Text--"{res.text}"; Images--"{txt}".')
    else:
        logger.info(f'ERROR - Slack notification unsuccessfully sent with responses:  Text--"{res.text}"; Images--"{txt}".')

    return