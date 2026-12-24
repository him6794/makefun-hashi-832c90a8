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
    def propagate(dom, trail):
        changed=True
        need_conn = True
        while changed:
            changed=False
            for i in range(len(islands)):
                digit=digits[i]
                es=island_edges[i]
                tlo=0; thi=0
                for e in es:
                    lo,hi=dom[e]; tlo+=lo; thi+=hi
                if tlo>digit or thi<digit: return False
                for e in es:
                    lo,hi=dom[e]
                    nlo=max(lo, digit-(thi-hi))
                    nhi=min(hi, digit-(tlo-lo))
                    if nlo>nhi: return False
                    if (nlo,nhi)!=(lo,hi):
                        if not trail or trail[-1][0]!=e: trail.append((e, dom[e]))
                        dom[e]=(nlo,nhi); changed=True
            for a,b in crossings:
                if dom[a][0]>0 and dom[b][1]>0:
                    if not trail or trail[-1][0]!=b: trail.append((b, dom[b]))
                    dom[b]=(0,0); changed=True
                if dom[b][0]>0 and dom[a][1]>0:
                    if not trail or trail[-1][0]!=a: trail.append((a, dom[a]))
                    dom[a]=(0,0); changed=True
            if changed: need_conn=True
            # connectivity over edges that may still be used
            if need_conn and len(islands)>1:
                need_conn=False
                parent=list(range(len(islands)))
                for e,(i,j,_,_) in enumerate(edges):
                    if dom[e][1]>0:
                        ri=i
                        while parent[ri]!=ri: parent[ri]=parent[parent[ri]]; ri=parent[ri]
                        rj=j
                        while parent[rj]!=rj: parent[rj]=parent[parent[rj]]; rj=parent[rj]
                        if ri!=rj: parent[ri]=rj
                seen_roots=set()
                for i in range(len(islands)):
                    ri=i
                    while parent[ri]!=ri: parent[ri]=parent[parent[ri]]; ri=parent[ri]
                    seen_roots.add(ri)
                    if len(seen_roots)>1: return False
        return True
    def search(dom):
        trail=[]
        if not propagate(dom, trail):
            for e,old in reversed(trail): dom[e]=old
            return None
        # pick edge with smallest domain >1
        best=None; best_sz=99
        for e,(lo,hi) in enumerate(dom):
            if hi>lo and hi-lo+1<best_sz:
                best=e; best_sz=hi-lo+1
                if best_sz==2: break
        if best is None:
            return [dom[e][0] for e in range(len(edges))]
        saved=dom[best]
        for v in range(dom[best][1], dom[best][0]-1, -1):
            dom[best]=(v,v)
            res=search(dom)
            if res is not None: return res
        dom[best]=saved
        for e,old in reversed(trail): dom[e]=old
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
