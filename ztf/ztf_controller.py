import ztf.ztf_stream_fetcher as sfe
import ztf.ztf_stream_filter as sfi
import ztf.ztf_stream_annotator as sa
import ztf.ztf_stream_writer as sw
import ztf.ztf_object_fetcher as owe
import fastfinder.controller as fc


def ZTFstream(logger, debug):

    # fetch the alertsream from Lasair
    logger.info("Fetching Lasair Alertstream...")
    alertstream, LClient = sfe.LasairStreamFetcher(logger, debug)
    if len(alertstream) == 0:
        logger.warning("Fetch Failed! Cannot proceed with Fastfinder annotations.")
        exit()
    else:
        logger.info("Fetch Completed!")

    # filter the objects retrieved from the alertsream to quick dump slow longlived
    logger.info("Dumping bad Objects...")
    alertstream = sfi.LasairStreamFilter(alertstream, logger)
    logger.info("Dump Completed!")

    # call the controller of the fastfinder classifier
    # pass in the list of objects from the alertsream and recieve annotations back
    logger.info("Obtaining FastFinder Annotations...")
    annotations = fc.controller('stream', alertstream, logger, debug)
    #logger.info("Classifications Finished!")

    # write out the annotations to Lasair
    logger.info("Writing Annotations To Lasair...")
    sw.LasairAnnotationWriter(annotations, LClient, logger)
    logger.info("Write-up Completed!")



def ZTFobject(objectID, logger, debug):

    # fetch the alertsream from Lasair
    logger.info("Fetching ZTF Object...")
    ztfobject = owe.LasairObjectFetcher(objectID, logger)
    if len(ztfobject) == 0:
        logger.warning("Fetch Failed! Cannot proceed with Fastfinder analysis.")
        exit()
    else:
        logger.info("Fetch Completed!")

    # call the controller of the fastfinder classifier
    # pass in the list of objects from the alertsream and recieve annotations back
    logger.info("Obtaining FastFinder Annotations...")
    fc.controller('object', ztfobject, logger, debug)
    #logger.info("Classifications Finished!")

