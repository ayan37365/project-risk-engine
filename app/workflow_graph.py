import networkx as nx

def build_workflow_dag(tasks: list[str], dependency_edges: list[tuple]) -> dict:
    G = nx.DiGraph()
    G.add_nodes_from(tasks)
    G.add_edges_from(dependency_edges)
    
    # Remove simple cycles to ensure DAG
    try:
        cycles = list(nx.simple_cycles(G))
        for cycle in cycles:
            G.remove_edge(cycle[0], cycle[1])
    except Exception:
        pass
        
    total_nodes = G.number_of_nodes()
    total_edges = G.number_of_edges()
    
    try:
        longest_path = nx.dag_longest_path_length(G)
    except nx.NetworkXUnfeasible:
        longest_path = 0
        
    in_degree = dict(G.in_degree())
    out_degree = dict(G.out_degree())
    
    # Identify bottlenecks (nodes with highest degree)
    bottlenecks = []
    for node in G.nodes():
        if in_degree.get(node, 0) + out_degree.get(node, 0) >= 2:
            bottlenecks.append(node)
            
    bottlenecks = sorted(bottlenecks, key=lambda x: in_degree.get(x, 0) + out_degree.get(x, 0), reverse=True)
    
    return {
        "total_nodes": total_nodes,
        "total_edges": total_edges,
        "critical_path_length": longest_path,
        "bottlenecks": bottlenecks
    }
