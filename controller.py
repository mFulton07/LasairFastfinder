import logging
from datetime import datetime
import stream.stream_fetch as sf
import stream.stream_annotate as sa
import stream.stream_write as sw

#Create and configure logger
datetime_now = datetime.now().strftime("logs/%Y-%m-%dT%H:%M:%S")
logging.basicConfig(filename=f"{datetime_now}.log",
                    format='%(asctime)s %(message)s',
                    filemode='w')
#Creating the logger object
logger=logging.getLogger()
#Setting the threshold of logger to DEBUG to output all logging messages to the logfile
logger.setLevel(logging.DEBUG)

# Log the starting time of the annotator
logger.info("INFO - Lasair-Fastfinder Started.")

# fetch the alertsream from Lasair
logger.info("INFO - Fetching Lasair Alertstream...")
alertstream, LClient = sf.LasairStreamFetcher(logger)
if len(alertstream) == 0:
    exit()
logger.info("INFO - Fetch Completed!")

# annotate the objects retrieved from the alertsream
logger.info("INFO - Annotating Objects...")
annotations = sa.StreamAnnotator(alertstream, logger)
logger.info("INFO - Annotations Completed!")

# write out the annotations to Lasair
logger.info("INFO - Writing Annotations To Lasair...")
sw.LasairAnnotationWriter(annotations, LClient, logger)
logger.info("INFO - Write-up Completed!")
