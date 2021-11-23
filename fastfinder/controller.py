import fastfinder.templates.loader as ftl
import fastfinder.features.lc_modeller as fflcm
import fastfinder.debug.lc_model_plotter as fdlcmp

def controller(alertstream, logger):

    debug_mode = 1

    # load in the fast finder template datastores
    templates = ftl.loadTemplates(logger)

    # create singleband lightcurve models for the templates and objects in the alertstream
    alertstream, templates = fflcm.modelLightCurves(alertstream, templates, logger)

    if debug_mode == 1:

        # Deal with objects in the alertstream first
        for object in alertstream:
            
            # iterate through the different singleband lightcurves
            for filter in object['lightcurve']['raw_singlebands']:

                if filter in object['lightcurve']['model_singlebands']:
                    rawdata = object['lightcurve']['raw_singlebands'][filter]
                    modeldata = object['lightcurve']['model_singlebands'][filter]
                    fdlcmp.plotModelLightCurves('obj', rawdata, modeldata, object['objectId']+' -- '+filter, logger)
        
        # Deal with templates in the template datastore next
        for spec_type in templates:

            # iterate through each of the templates of the different spectral types
            for template in templates[spec_type]:

                # iterate through the different singleband lightcurves
                for filter in templates[spec_type][template]['lightcurve']['raw_singlebands']:

                    if filter in templates[spec_type][template]['lightcurve']['model_singlebands']:
                        rawdata = templates[spec_type][template]['lightcurve']['raw_singlebands'][filter]
                        modeldata = templates[spec_type][template]['lightcurve']['model_singlebands'][filter]
                        fdlcmp.plotModelLightCurves('temp', rawdata, modeldata, spec_type+' -- '+template+' -- '+filter, logger)
        



    return 0