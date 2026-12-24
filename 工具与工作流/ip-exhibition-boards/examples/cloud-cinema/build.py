"""python -B build.py brief.json 新目录 --ai"""
import sys
from pathlib import Path

# Keep the example independent of a user's installed skills directory.
SCRIPTS = Path(__file__).resolve().parents[2] / "skill" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from collection import run
from 羊演员 import draw
from 场景 import backdrop

if __name__=="__main__":
    run(draw,backdrop)
