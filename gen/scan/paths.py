"""Where things are. Override with SCAN_LIB (downloaded scans), SCAN_OUT (work files), SCAN_TMP (pictures to look at)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; SITE = os.path.abspath(HERE + '../../site') + '/'
LIB = os.environ.get('SCAN_LIB', os.path.expanduser('~/vice-scans')).rstrip('/') + '/'; OUT = os.environ.get('SCAN_OUT', HERE + 'out').rstrip('/') + '/'; TMP = os.environ.get('SCAN_TMP', '/tmp/scan').rstrip('/') + '/'
for d in (OUT, TMP): os.makedirs(d, exist_ok=True)
