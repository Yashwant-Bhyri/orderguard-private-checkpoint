"""Read only one opted-in paper owner's frozen cut. No operational actions."""
import argparse,json
from pathlib import Path
from compare import audit
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'paper_shared_capacity_v1/observed'
PIN='0fdf2a030dcf174575a31fb6eaa1bde3d716e63d5eecd2c878a9d893280907a6'
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pool',choices=('pool-P','pool-Q'))
    ap.add_argument('--with-returns',action='store_true',help='separately verify local commit returns, otherwise decisions stay unknown')
    ap.add_argument('--with-capacity-arithmetic',action='store_true',help='opt in to v2 additive opening-capacity diagnostics')
    a=ap.parse_args();print(json.dumps(audit(SOURCE,PIN,a.pool,include_returns=a.with_returns,include_arithmetic=a.with_capacity_arithmetic),indent=2))
