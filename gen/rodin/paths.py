"""where things are: work files (never committed) go to RODIN_WORK, the finished characters into site/"""
import os, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[1]; WORK = pathlib.Path(os.environ.get('RODIN_WORK', HERE / 'work')); WORK.mkdir(exist_ok=True); WK = str(WORK) + '/'
sys.path[:0] = [str(HERE), str(REPO / 'gen/humans')]
