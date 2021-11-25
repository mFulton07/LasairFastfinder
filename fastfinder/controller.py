import fastfinder.templates.loader as ftl
import fastfinder.features.lc_modeller as fflcm
import fastfinder.debug.lc_model_plotter as fdlcmp

def controller(alertstream, logger):

    debug_mode = 1

    # load in the fast finder template datastores
    templates = ftl.loadTemplates(logger)

    # create singleband lightcurve models for the templates and objects in the alertstream
    alertstream, templates = fflcm.modelLightCurves(alertstream, templates, logger)

    # if debug mode is enabled plot the model lightcurves against the real data lightcurves  
    if debug_mode == 1:
        fdlcmp.setupModelLightCurves(alertstream, templates, logger)
        



    return 0