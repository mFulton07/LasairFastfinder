import stream.stream_fetch as sf
import stream.stream_annotate as sa
import stream.stream_write as sw

# fetch the alertsream from Lasair
print()
print('Fetching Lasair Stream...')
alertstream, LClient = sf.LasairStreamFetcher()
if len(alertstream) == 0:
    exit()
print('Fetch Completed!')

print('Annotating Stream...')
# annotate the alertstream
annotations = sa.StreamAnnotator(alertstream)
print('Annotations Completed!')

print('Writing Annotations To Lasair...')
# write out the annotations to Lasair
sw.LasairAnnotationWriter(annotations, LClient)
print('Write-up Completed!')
