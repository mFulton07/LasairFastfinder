import properties

################################################
# finally write back the object annotations to Lasair
def LasairAnnotationWriter(alertsream, LClient, logger):

    objects_annotated_csv = ""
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
        except Exception as err:
            obj_id = object['objectId']
            logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    objects_annotated_csv = objects_annotated_csv.rstrip(', ')
    logger.info('INFO - Objects Annotated: ' + objects_annotated_csv)

    return