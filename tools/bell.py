import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'sameboy-harness', 'python'))
from nav import *
def to_bonus(g, frames=900):
    """pregoal state: pretend the goal bell was rung ($A24F) and walk into the goal door"""
    g.poke(0xa24f,1); g.down('RB'); seq=[]
    for i in range(frames//5):
        g.wait(5); x=st(g)
        if x==4: g.poke(0xa24f,1)
        if x!=4: g.up('RB')
        if not seq or seq[-1]!=x: seq.append(x)
    return seq
