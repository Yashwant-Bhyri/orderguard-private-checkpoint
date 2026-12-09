"""Route the normal candidate executable through the source-identity mutant."""
import sys,os
from pathlib import Path
home=Path(__file__).resolve().parent
os.execv(sys.executable,[sys.executable,'-B',str(home/'mutant_scope_wire.py'),sys.executable,'-B',str(home.parent/'w1_proof_receipt'/'candidate.py'),*sys.argv[1:]])
