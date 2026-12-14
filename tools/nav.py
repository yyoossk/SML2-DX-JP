import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'sameboy-harness', 'python'))
from gr import GR
def st(g): return g.peek(0xff9b)[0]
def until(g,cond,maxf=3000,step=5):
    for i in range(0,maxf,step):
        if cond(): return i
        g.wait(step)
    return -1
def boot_to_map(rom,sav=None):
    g=GR(rom,sav=sav); g.wait(400); g.press('S',6,60)
    until(g,lambda: st(g)==26)
    g.wait(60); g.press('S',6,60)
    until(g,lambda: st(g)==20); g.wait(60)
    return g
def enter(g):
    g.press('A',6,30); until(g,lambda: st(g)==4); return g
