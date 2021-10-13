import stream.stream_fetch as sf
import stream.stream_annotate as sa
import stream.stream_write as sw

# fetch the alertsream from Lasair
alertstream, LClient = sf.LasairStreamFetcher()
if len(alertstream) == 0:
    exit()

# annotate the alertstream
annotations = sa.StreamAnnotator(alertstream)

# write out the annotations to Lasair
sw.LasairAnnotationWriter(annotations, LClient)