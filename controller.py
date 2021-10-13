import stream.stream_fetch as sf
import stream.stream_annotate as sa

# fetch the alertsream from Lasair
alertstream = sf.LasairStreamFetcher()
if len(alertstream) == 0:
    exit()

# annotate the alertstream
annotations = sa.StreamAnnotator(alertstream)





print ("ABBA")