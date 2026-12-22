"""Corner visibility graph shared by the M-16 arena and Titan pursuits."""
import heapq,math
from functools import lru_cache
import pygame as pg
from jumpingjack.gyrosphere import Gyrosphere,RADIUS

DEFAULT_MARGIN=math.ceil(RADIUS*2+4)

@lru_cache(maxsize=4)
def graph(layout,margin=DEFAULT_MARGIN,bounds=(34,32,1246,632)):
    left,top,right,bottom=bounds
    walls=[pg.Rect(round(x),round(y),round(w),round(h)).inflate(margin,margin) for x,y,w,h in layout]
    clear=lambda a,b:not any(w.clipline(a,b) for w in walls)
    nodes=[]
    for wall in walls:
        for x,y in ((wall.left-1,wall.top-1),(wall.right+1,wall.top-1),(wall.left-1,wall.bottom+1),(wall.right+1,wall.bottom+1)):
            if left<=x<=right and top<=y<=bottom and not any(w.collidepoint(x,y) for w in walls):nodes.append((x,y))
    nodes=tuple(dict.fromkeys(nodes))
    edges={i:[(j,math.dist(a,b)) for j,b in enumerate(nodes) if j!=i and clear(a,b)] for i,a in enumerate(nodes)}
    return walls,nodes,edges

class ArenaGyrosphere(Gyrosphere):
    def plan(self,hero,platforms,camera,camera_x=0.):
        walls,nodes,edges=graph(tuple((p.x,p.y,p.w,p.h) for p in platforms))
        start=(self.x,self.y);target=(hero.x,hero.y-hero.body_height/2)
        return corner_path(start,target,walls,nodes,edges)


def corner_path(start,target,walls,nodes,edges):
    # A crouching hero's centre can be one pixel inside the clearance
    # margin above a support. Approach its nearest free edge rather than
    # abandoning pursuit because that exact centre is not navigable.
    for wall in walls:
        if wall.collidepoint(target):
            x,y=target
            candidates=[(x,wall.top-1),(x,wall.bottom+1),(wall.left-1,y),(wall.right+1,y)]
            free=[p for p in candidates if not any(w.collidepoint(p) for w in walls)]
            if free:target=min(free,key=lambda p:math.dist(p,target))
    clear=lambda a,b:not any(w.clipline(a,b) for w in walls)
    if clear(start,target):return [target]
    queue=[];cost={};parent={}
    for i,node in enumerate(nodes):
        if clear(start,node):cost[i]=math.dist(start,node);heapq.heappush(queue,(cost[i],i))
    goal=None;best=math.inf
    while queue:
        value,i=heapq.heappop(queue)
        if value!=cost[i] or value>=best:continue
        if clear(nodes[i],target):
            candidate=value+math.dist(nodes[i],target)
            if candidate<best:best=candidate;goal=i
        for j,distance in edges[i]:
            candidate=value+distance
            if candidate<cost.get(j,math.inf):cost[j]=candidate;parent[j]=i;heapq.heappush(queue,(candidate,j))
    if goal is None:return []
    path=[goal]
    while path[-1] in parent:path.append(parent[path[-1]])
    return [nodes[i] for i in reversed(path)]+[target]
