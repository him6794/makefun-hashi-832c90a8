import os, sys
sys.setrecursionlimit(10000)
I=os.getenv('MAKEFUN_INPUT_DIR') or os.getenv('INPUT_DIR') or '/input'
O=os.getenv('MAKEFUN_OUTPUT_DIR') or os.getenv('OUTPUT_DIR') or '/output'
def solve(board):
    R=len(board); C=len(board[0]) if R else 0
    islands=[]
    idx={}
    for r in range(R):
        for c in range(C):
            if board[r][c].isdigit(): idx[(r,c)]=len(islands); islands.append((r,c,int(board[r][c])))
    edges=[]  # (i, j, cells list of (r,c), horizontal bool)
    for i,(r,c,_) in enumerate(islands):
        for dr,dc in ((-1,0),(1,0),(0,-1),(0,1)):
            rr,cc=r+dr,c+dc; path=[]
            while 0<=rr<R and 0<=cc<C and board[rr][cc]=='.':
                path.append((rr,cc)); rr+=dr; cc+=dc
            if 0<=rr<R and 0<=cc<C and board[rr][cc].isdigit():
                j=idx[(rr,cc)]
                if j>i: edges.append((i,j,path,dc!=0))
    island_edges=[[] for _ in islands]
    for ei,(i,j,_,_) in enumerate(edges):
        island_edges[i].append(ei); island_edges[j].append(ei)
    ilo=[0]*len(islands); ihi=[2*len(island_edges[i]) for i in range(len(islands))]
    # Crossings: map each cell on a horizontal edge to that edge, then a
    # vertical edge crosses it iff any of its cells is in the map.
    crossings=[]
    hcell={}
    for ei,(i,j,path,h) in enumerate(edges):
        if h:
            for cell in path: hcell[cell]=ei
    seen=set()
    for ei,(i,j,path,h) in enumerate(edges):
        if h: continue
        for cell in path:
            a=hcell.get(cell)
            if a is not None and a!=ei and (a,ei) not in seen:
                seen.add((a,ei)); crossings.append((a,ei))
    digits=[d for _,_,d in islands]
    edge_crossings=[[] for _ in edges]
    for ci,(a,b) in enumerate(crossings):
        edge_crossings[a].append(ci); edge_crossings[b].append(ci)
    from collections import deque
    def propagate(dom, trail, seed=None, conn0=False):
        # seed=None: full initial scan. Otherwise seed=(island, crossing)
        # pairs touched by the single edge assigned since the last fixpoint;
        # set_dom cascades from there, so only affected islands/crossings run.
        if seed is None:
            dirty=deque(range(len(islands))); in_d=bytearray(len(islands))
            for i in dirty: in_d[i]=1
            pcross=deque(range(len(crossings))); in_c=bytearray(len(crossings))
            for ci in pcross: in_c[ci]=1
            conn_dirty=True
        else:
            dirty=deque(seed[0]); in_d=bytearray(len(islands))
            for i in dirty: in_d[i]=1
            pcross=deque(seed[1]); in_c=bytearray(len(crossings))
            for ci in pcross: in_c[ci]=1
            conn_dirty=conn0
        def push_island(i):
            if not in_d[i]: in_d[i]=1; dirty.append(i)
        def push_cross(ci):
            if not in_c[ci]: in_c[ci]=1; pcross.append(ci)
        def set_dom(e, nd):
            nonlocal conn_dirty
            if not trail or trail[-1][0]!=e: trail.append((e, dom[e]))
            old=dom[e]; i,j=edges[e][0],edges[e][1]
            if nd!=old:
                if old[1]>0 and nd[1]==0: conn_dirty=True
                ilo[i]+=nd[0]-old[0]; ihi[i]+=nd[1]-old[1]
                ilo[j]+=nd[0]-old[0]; ihi[j]+=nd[1]-old[1]
            dom[e]=nd
            push_island(i); push_island(j)
            for ci in edge_crossings[e]: push_cross(ci)
        while dirty or pcross:
            while dirty:
                i=dirty.popleft(); in_d[i]=0
                digit=digits[i]; es=island_edges[i]
                tlo,thi=ilo[i],ihi[i]
                if tlo>digit or thi<digit: return False
                for e in es:
                    lo,hi=dom[e]
                    nlo=max(lo, digit-(thi-hi)); nhi=min(hi, digit-(tlo-lo))
                    if nlo>nhi: return False
                    if (nlo,nhi)!=(lo,hi):
                        set_dom(e,(nlo,nhi))
            while pcross:
                ci=pcross.popleft(); in_c[ci]=0
                a,b=crossings[ci]
                if dom[a][0]>0 and dom[b][1]>0:
                    set_dom(b,(0,0))
                if dom[b][0]>0 and dom[a][1]>0:
                    set_dom(a,(0,0))
        if conn_dirty and len(islands)>1:
            parent=list(range(len(islands)))
            for e,(i,j,_,_) in enumerate(edges):
                if dom[e][1]>0:
                    ri=i
                    while parent[ri]!=ri: parent[ri]=parent[parent[ri]]; ri=parent[ri]
                    rj=j
                    while parent[rj]!=rj: parent[rj]=parent[parent[rj]]; rj=parent[rj]
                    if ri!=rj: parent[ri]=rj
            roots=set()
            for i in range(len(islands)):
                ri=i
                while parent[ri]!=ri: parent[ri]=parent[parent[ri]]; ri=parent[ri]
                roots.add(ri)
                if len(roots)>1: return False
        return True
    def _assign(e, nd, dom):
        old=dom[e]
        if nd!=old:
            i,j=edges[e][0],edges[e][1]
            ilo[i]+=nd[0]-old[0]; ihi[i]+=nd[1]-old[1]
            ilo[j]+=nd[0]-old[0]; ihi[j]+=nd[1]-old[1]
            dom[e]=nd
    def search(dom, seed=None, conn0=False):
        trail=[]
        if not propagate(dom, trail, seed, conn0):
            for e,old in reversed(trail): _assign(e,old,dom)
            return None
        # pick edge with smallest domain >1
        best=None; best_sz=99; best_x=-1
        for e,(lo,hi) in enumerate(dom):
            if hi>lo and hi-lo+1<=best_sz:
                x=len(edge_crossings[e])
                if hi-lo+1<best_sz or x>best_x:
                    best=e; best_sz=hi-lo+1; best_x=x
        if best is None:
            return [dom[e][0] for e in range(len(edges))]
        saved=dom[best]
        bi,bj=edges[best][0],edges[best][1]
        for v in range(dom[best][1], dom[best][0]-1, -1):
            _assign(best,(v,v),dom)
            res=search(dom, ((bi,bj), edge_crossings[best]), saved[1]>0 and v==0)
            if res is not None: return res
        _assign(best,saved,dom)
        for e,old in reversed(trail): _assign(e,old,dom)
        return None
    vals=search([(0,2)]*len(edges))
    out=[list(row) for row in board]
    for (i,j,path,h),v in zip(edges,vals):
        if v:
            ch=('-' if v==1 else '=') if h else ('|' if v==1 else '#')
            for r,c in path: out[r][c]=ch
    return [''.join(row) for row in out]
os.makedirs(O,exist_ok=True)
for f in sorted(os.listdir(I)):
    if not f.endswith('.in'): continue
    lines=open(I+'/'+f).read().splitlines()
    R,C=map(int,lines[0].split())
    board=lines[1:1+R]
    out=solve(board)
    open(O+'/'+f[:-3]+'.out','w').write('\n'.join(out)+'\n')
