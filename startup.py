import os
import argparse
import logging
import math
from datetime import datetime
from astropy.time import Time
import ztf.ztf_controller as zc


#Passable arguments when calling the Startup script 
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Running Fastfinder: The Fast-transient lightcurve identifier tool.')

    parser.add_argument('-mode', dest='fastfinderMode', type=str, choices=['STREAM','OBJECT'], help='Run either Fastfinder automatcially on an alert-stream or manually on a specific object in a telescope system. Mandatory - default: "STREAM".', default = 'STREAM')
    parser.add_argument('-system', dest='telescopeSystem', type=str, choices=['ATLAS','LSST','PAN-STARRS','ZTF'], help='Telescope system on which to run Fastfinder. Mandatory - default: "ZTF". Note that "ATLAS and "PANSTARRS" are unavailable if running Fastfinder in "AUTO" mode.', default = 'ZTF')
    parser.add_argument('-objid', dest='objectID', type=str, help='ID of an individual object in a telescope system. Required only if running Fastfinder Manually.', default = None)
    parser.add_argument('-mjdrange', dest='mjdClip', type=float, nargs=2, help='Restrict the MJD range [Min, Max] when running Fastfinder in Object mode. Optional - default: Unrestricted', default = [None, None])
    parser.add_argument('-debug', dest='debug', type=int, choices=[1,0], help='Run Fastfinder with the Debug modules turned on/off. Mandatory - default: Off', default = 0)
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
    zc.ZTFstream(logger, args.debug)
elif args.fastfinderMode == 'OBJECT' and args.telescopeSystem == 'ZTF':

    # If running OBJECT mode then define the mjd range based on user input
    if args.mjdClip[0] is None:
        args.mjdClip[0] = 0.0
    if args.mjdClip[1] is None:
        args.mjdClip[1] = math.ceil(Time.now().mjd * 10) / 10

    # Quick sanity checks for user inputs.
    if args.mjdClip[1] <= args.mjdClip[0]:
        logger.error("Error parsing MJD range. Max MJD cannot be greater-than / equal-to Min MJD.")
        os._exit(0) 
    if "ZTF" not in args.objectID:
        logger.error("Error parsing ZTF object. Not a valid ZTF object ID.")
        os._exit(0) 

    zc.ZTFobject(args.objectID, args.mjdClip, logger, args.debug)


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