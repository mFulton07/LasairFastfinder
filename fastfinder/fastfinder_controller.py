import fastfinder.templates.loader as ftl
import fastfinder.features.lc_modeller as fflcm
import fastfinder.features.lc_extractor as fflce
import fastfinder.features.feat_contrastor as fffc
import fastfinder.debug.lc_model_plotter as fdlcmp


def controller(mode, objectset, logger, debug):
    
    # load in the fast finder template datastores
    templates = ftl.loadTemplates(logger)

    # create singleband lightcurve models for the templates and objects in the list of objects
    objectset, templates = fflcm.modelLightCurves(objectset, templates, logger)

    # if debug mode is enabled plot the model lightcurves against the real data lightcurves  
    if debug == 1:
        fdlcmp.setupModelLightCurves(objectset, templates, logger)
    
    # extract the brief lightcurve features for objects in the alert stream 
    # and compare to fastfinder thresholds for annotations
    if mode == 'STREAM':
        objectset = fflce.fastFeatureExtractor(objectset, logger)
        objectset = fffc.contrastFeatureThresholds(objectset, logger)
    
    if mode == 'OBJECT':
        objectset = fflce.fastFeatureExtractor(objectset, logger)
        objectset = fffc.contrastFeatureThresholds(objectset, logger)

    return objectset