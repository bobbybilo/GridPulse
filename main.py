def cascade(graph,loads,limits,failed):
    loads=dict(loads); dead=set(); pending=set(failed); rounds=[]
    while pending:
        dead.update(pending); rounds.append(sorted(pending))
        for n in sorted(pending):
            live=set(graph[n])-dead
            for k in live: loads[k]+=loads[n]/len(live)
            loads[n]=0
        pending={n for n in loads if n not in dead and loads[n]>limits[n]}
    return rounds
def demo():
    result=cascade({0:[1],1:[0,2],2:[1]},{0:5,1:5,2:5},{0:9,1:9,2:9},{0}); assert result==[[0],[1],[2]]; print(result)

if __name__ == "__main__":
    demo()
