import fastfinder.templates.loader as ftl
import fastfinder.features.lc_modeller as fflcm
import fastfinder.debug.lc_model_plotter as fdlcmp

def controller(mode, objectset, logger, debug):
    
    # load in the fast finder template datastores
    templates = ftl.loadTemplates(logger)

    # create singleband lightcurve models for the templates and objects in the list of objects
    objectset, templates = fflcm.modelLightCurves(objectset, templates, logger)

    # if debug mode is enabled plot the model lightcurves against the real data lightcurves  
    if debug == 1:
        fdlcmp.setupModelLightCurves(objectset, templates, logger)
        



    return 0