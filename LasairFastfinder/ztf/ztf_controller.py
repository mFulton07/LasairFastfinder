from .ztf_stream_fetcher import LasairStreamFetcher as sfe
from .ztf_stream_filter import LasairStreamFilter as sfi
from .ztf_object_fetcher import LasairObjectFetcher as owe
from .ztf_writer import LasairObjectWriter as w
from ..fastfinder import fastfinder_controller as fc


def ZTFstream(logger, debug):

    # fetch the alertsream from Lasair
    logger.info("Fetching Lasair Alertstream...")
    alertstream, LClient = sfe.LasairStreamFetcher(logger, debug)
    if len(alertstream) == 0:
        logger.warning("Fetch Failed! Cannot proceed with Fastfinder analysis.")
        exit()
    else:
        logger.info("Fetch Completed!")

    # filter the objects retrieved from the alertsream to quick dump slow longlived
    logger.info("Dumping bad Objects...")
    alertstream = sfi.LasairStreamFilter(alertstream, logger)
    if len(alertstream) == 0:
        logger.warning("All objects were dumped! Cannot proceed with Fastfinder analysis.")
        exit()
    else:
        logger.info("Dump Completed!")


    # call the controller of the fastfinder classifier
    # pass in the list of objects from the alertsream and recieve an annotated alertstream back
    logger.info("Obtaining FastFinder Lightcurve Features...")
    alertstream = fc.controller('STREAM', alertstream, logger, debug)
    logger.info("Lightcurve Features Obtained!")

    # write out the annotations to Lasair
    logger.info("Writing Annotations To Lasair...")
    w.LasairStreamWriter(alertstream, LClient, logger, debug)
    logger.info("Write-up Completed!")



def ZTFobject(objectID, logger, debug):

    # fetch the alertsream from Lasair
    logger.info("Fetching ZTF Object...")
    ztfobject, LClient = owe.LasairObjectFetcher(objectID, logger)
    if len(ztfobject) == 0:
        logger.warning("Fetch Failed! Cannot proceed with Fastfinder analysis.")
        exit()
    else:
        logger.info("Fetch Completed!")

    # run the object through the filtering process to clean the lightcurve and see if it would survive the in the Alert Stream ingest.
    logger.info("Checking Lightcuvre Quality...")
    ztfobject = sfi.LasairStreamFilter(ztfobject, logger)
    if len(ztfobject) == 0:
        logger.warning("The object was dumped! Cannot proceed with Fastfinder analysis.")
        exit()
    else:
        logger.info("Check Completed!")

    # call the controller of the fastfinder classifier
    # pass in the object and recieve annotations back
    logger.info("Obtaining FastFinder Lightcurve Features...")
    fc.controller('OBJECT', ztfobject, logger, debug)
    logger.info("Lightcurve Features Obtained!")

    #DO EXTRA INFO (TBD)

    # write out the annotations to Lasair
    logger.info("Writing Annotations To Lasair...")
    w.LasairObjectWriter(ztfobject, LClient, logger, debug)
    logger.info("Write-up Completed!")

