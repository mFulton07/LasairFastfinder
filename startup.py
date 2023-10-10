import os
import argparse
import logging
from datetime import datetime
import ztf.ztf_controller as zc


#Passable arguments when calling the Startup script 
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Running Fastfinder: The Fast-transient lightcurve identifier tool.')

    parser.add_argument('-mode', dest='fastfinderMode', choices=['STREAM','OBJECT'], help='Run either Fastfinder automatcially on an alert-stream or manually on a specific object in a telescope system. Mandatory - default: "STREAM".', default = 'OBJECT')
    parser.add_argument('-system', dest='telescopeSystem', choices=['ATLAS','LSST','PAN-STARRS','ZTF'], help='Telescope system on which to run Fastfinder. Mandatory - default: "ZTF". Note that "ATLAS and "PANSTARRS" are unavailable if running Fastfinder in "AUTO" mode.', default = 'ZTF')
    parser.add_argument('-objid', dest='objectID', help='ID of an individual object in a telescope system. Required only if running Fastfinder Manually.', default = 'ZTF23abgsmsg')
    parser.add_argument('-debug', dest='debug', choices=[1,0], help='Run Fastfinder with the Debug modules turned on/off. Mandatory - default: Off', default = 1)
    args = parser.parse_args()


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


# Log the starting time and config of the Fastfinder iteration
logger.info(f"Fastfinder started with config: {args}")

# Determine which functions to run based on user input
if args.fastfinderMode == 'STREAM' and args.telescopeSystem == 'ZTF':
    zc.ZTFstream(logger, int(args.debug))
elif args.fastfinderMode == 'OBJECT' and args.telescopeSystem == 'ZTF':
    zc.ZTFobject(args.objectID, logger, int(args.debug))


# Clear out the Fastfinder outputs folder once the Fastfinder iteration has completed 
def delete_files_in_outputs(directory_path):
    try:
        allfiles = os.listdir(directory_path)
        plotfiles = [allfile for allfile in allfiles if allfile != '__init__.py']
        for file in plotfiles:
            file_path = os.path.join(directory_path, file)
            if os.path.isfile(file_path):
                os.remove(file_path)
        logger.info("Outputs directory cleared.")
    except OSError as err:
        logger.error("Error clearing outputs directory -- " + str(err))
directory_path = 'fastfinder/outputs/'
delete_files_in_outputs(directory_path)

# log the ending time of the Fastfinder iteration.
logger.info(f"Fastfinder finished successfully.")