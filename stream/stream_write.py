import lasair

################################################
# finally write back the object annotations to Lasair
def LasairAnnotationWriter(annotations, LClient):

    for object in annotations:

        # Use the same Lasair client to write back annotations
        LClient.annotate(
            object['topic_out'], 
            object['version'],
            object['objectId'], 
            object['classification'],
            object['explanation'],
            object['acc_factor'], 
            object['classdict'], 
            object['url']
        )
    print(object['objectId'], '-- annotated!')

    return