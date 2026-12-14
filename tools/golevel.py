import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'sameboy-harness', 'python'))
from nav import *
POS={0:0,1:35,2:34,3:33,4:36,5:32,6:40,7:41,8:42,9:43,11:50,12:51,13:52,14:53,16:60,17:61,19:63,21:70,22:72,23:73,26:80,27:81,28:82,29:83,31:5}
def go_level(rom,lv,state='st/map.st'):
    g=GR(rom,state=state)
    g.poke(0xa840,POS[lv]); g.press('A',6,0)
    until(g,lambda: st(g)==4,1500)
    return g
