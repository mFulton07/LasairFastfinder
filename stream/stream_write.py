import lasair
import time

################################################
# finally write back the object annotations to Lasair
def LasairAnnotationWriter(annotations, LClient, logger):

    objects_annotated_csl = ""
    for object in annotations:

        # Use the same Lasair client to write back annotations
        try:
            LClient.annotate(
                object['topic_out'],
                object['objectId'],
                object['classification'],
                object['version'],
                object['explanation'],
                object['classdict'],
                object['url']
            )
            objects_annotated_csl = objects_annotated_csl + "'" + object['objectId'] + "', "
        except Exception as err:
            obj_id = object['objectId']
            logger.error(f'ERROR - Unable to post annotation for object: {obj_id} -- ' + str(err))
            
    objects_annotated_csl = objects_annotated_csl.rstrip(', ')
    logger.info('INFO - Objects Annotated: ' + objects_annotated_csl)

    return