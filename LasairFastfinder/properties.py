import os
moduleDirectory = os.path.dirname(os.path.realpath(__file__))
exec(open(moduleDirectory + "/__version__.py").read())

version        = __version__
group_id       = 'FastfinderBookmark'
topic_in       = 'lasair_144FastfinderFeederQuery'  # https://lasair-ztf.lsst.ac.uk/filters/97//
topic_out      = 'fastfinder'
token          = '46ddc46cc3803360318f98a7486e22112ac3ea6b'  # michael.fulton @ lasair-ztf
kafka_port     = 'kafka.lsst.ac.uk:9092'
endpoint       = 'https://lasair-ztf.lsst.ac.uk/api'
slackbot_url   = 'https://hooks.slack.com/services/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'
slackbot_token = 'xoxb-4531134433138-5843307003060-Qm9oe354KpE6LC1ZfbjfdJpB'

print(version)
