import fastfinder.templates.loader as ftl
import fastfinder.features.lc_modeller as fflcm

def controller(alertstream, logger):

    templates = ftl.loadTemplates(logger)

    alertstream = fflcm.modelLightcurves(alertstream, templates, logger)



    return 0