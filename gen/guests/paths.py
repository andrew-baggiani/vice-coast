"""where things are: downloads and work files (never committed) go to GUEST_WORK, the finished people into site/"""
import os, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[1]; WORK = pathlib.Path(os.environ.get('GUEST_WORK', HERE / 'work')); WORK.mkdir(exist_ok=True); WK = str(WORK) + '/'
os.environ.setdefault('RODIN_WORK', WK); sys.path[:0] = [str(HERE), str(REPO / 'gen/rodin'), str(REPO / 'gen/humans')]
