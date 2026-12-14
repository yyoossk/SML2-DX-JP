import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nav import *
ACTS=[('RB',0),('RB',8),('RB',20),('RB',30),('R',0),('R',15),('',0),('LB',10),('RB',30)]
def run(g,act):
    k,j=act
    g.down(k) if k else None
    if j: g.down('A'); g.wait(j); g.up('A'); g.wait(24-j if j<24 else 2)
    else: g.wait(24)
    if k: g.up(k)
def play(rom,state,out,maxsteps=400,seed=1,good=lambda s:s not in (4,9)):
    random.seed(seed)
    g=GR(rom,state=state); stack=[]; tmp=f'/tmp/ap{seed}'; os.makedirs(tmp,exist_ok=True)
    i=0; fails={}
    g.save_state(f'{tmp}/s0.st'); stack=[f'{tmp}/s0.st']
    while i<maxsteps:
        act=random.choice(ACTS)
        run(g,act); s=st(g); i+=1
        if s==4:
            p=f'{tmp}/s{len(stack)}.st'; g.save_state(p); stack.append(p); continue
        if good(s):
            g.save_state(out); g.close(); return s,len(stack)
        # died: back up a few steps
        back=fails.get(len(stack),0)+1; fails[len(stack)]=back
        n=max(1,len(stack)-min(back,len(stack)-1)) 
        stack=stack[:n]; g.load_state(stack[-1]); g.wait(1)
    g.close(); return None,len(stack)
if __name__=='__main__':
    print(play(sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 400))
