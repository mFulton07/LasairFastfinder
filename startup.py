import sys
import logging
from datetime import datetime
import stream.stream_fetch as ssfe
import stream.stream_filter as ssfi
import stream.stream_annotate as ssa
import stream.stream_write as ssw
import fastfinder.controller as fc

#Create and configure logger
datetime_now = datetime.now().strftime("logs/%Y-%m-%d")
logger = logging.getLogger('')
logger.setLevel(logging.INFO)
fh = logging.FileHandler(f'{datetime_now}.log')
#sh = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter('[%(asctime)s] %(levelname)s [%(filename)s.%(funcName)s] %(message)s', datefmt='%a, %d %b %Y %H:%M:%S')
fh.setFormatter(formatter)
#sh.setFormatter(formatter)
logger.addHandler(fh)
#logger.addHandler(sh)


# Log the starting time of the annotator
logger.info("Lasair-Fastfinder Started.")


# fetch the alertsream from Lasair
logger.info("Fetching Lasair Alertstream...")
alertstream, LClient = ssfe.LasairStreamFetcher(logger)
logger.info("Fetch Completed!")
if len(alertstream) == 0:
    logger.warning("No alerts were retrieved. Cannot proceed with Fastfinder annotations.")
    exit()


# filter the objects retrieved from the alertsream to quick dump slow longlived
logger.info("Dumping bad Objects...")
alertstream = ssfi.LasairStreamFilter(alertstream, logger)
logger.info("Dump Completed!")


# call the controller of the fastfinder classifier
# pass in the list of objects from the alertsream and recieve classifiactions back
logger.info("Obtaining FastFinder Classifications...")
classifiactions = fc.controller(alertstream, logger)
logger.info("Classifications Finished!")


# annotate the objects retrieved from the alertsream
logger.info("Annotating Objects...")
annotations = ssa.StreamAnnotator(alertstream, logger)
logger.info("Annotations Completed!")


# write out the annotations to Lasair
logger.info("Writing Annotations To Lasair...")
ssw.LasairAnnotationWriter(annotations, LClient, logger)
logger.info("Write-up Completed!")