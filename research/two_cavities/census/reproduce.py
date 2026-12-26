"""Run in this directory with Python 3.10+, g++ and OpenMP."""
from pathlib import Path
import os,sys,tempfile,subprocess
os.chdir(Path(__file__).resolve().parent)
if not __debug__:raise RuntimeError('Enable Python assertions for validation')
def run(*args,**kw):
    print(*args,flush=True)
    subprocess.run(args,check=True,**kw)
def script(name,*args):run(sys.executable,name+'.py',*args)
with tempfile.TemporaryDirectory() as folder:
    def compile_cpp(name):
        exe=Path(folder)/(name+'.exe')
        run('g++','-O3','-march=native','-std=c++20','-fopenmp',name+'.cpp','-o',exe)
        return exe
    if '--fresh' in sys.argv:
        for name in ['patterns','symmetry','groups','replay']:script(name)
        for name,src,out in [('symmetric','symmetry.txt','symmetric'),('subgroups','groups.in','groups'),('count','patterns.txt','counts')]:
            with open(src) as fin,open(out+'.txt','w') as fout:
                run(compile_cpp(name),stdin=fin,stdout=fout)
    script('build')
    script('fixtures',compile_cpp('witness'))
    script('explorer')
