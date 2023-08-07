export PYTHONFASTFINDER=/usr/local/swtools/python/atls/anaconda3/envs/fastfinder/bin/python
export FASTFINDERCODEBASE=/usr/local/ps1code/gitrelease/LasairFastfinder
export PYTHONPATH=/usr/local/ps1code/gitrelease/LasairFastfinder

cd $FASTFINDERCODEBASE
$PYTHONFASTFINDER $FASTFINDERCODEBASE/startup.py -mode='STREAM' -system='ZTF'

