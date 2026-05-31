import numpy as np
from solvers.bip_match_solver import BipMatchSolver


class BipGraph:
    """
    This class defines a bipartite graph, where the left nodes have service demands and
    right nodes have service capacities.

    Attributes:
        n_left_dmds (int): Number of left nodes with service demands.
        n_right_caps (int): Number of right nodes with service capacities.
        n_edges (int): Number of edges between left and right nodes.
        left_dmds (Numpy array of shape [n_left_dmds]): Demands of each left node.
        right_caps (Numpy array of shape [n_right_caps]): Capacities of each right node.
        node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
        edge_weights (Numpy array of shape [n_left_dmds, n_right_caps]): Weight matrix for edges between left and right nodes.
        opt_match (Numpy array of shape [n_left_dmds, n_right_caps]): Optimal match solution that maximizes total weight.
        greedy_match (Numpy array of shape [n_left_dmds, n_right_caps]): Greedy match solution aiming to maximize total weight.
    """

    def __init__(self, graph_id, node_adj, edge_weights, left_dmds, right_caps):
        """ Initialize a bipartite graph
        Args:
            left_dmds (Numpy array of shape [n_left_dmds]): Demands of each left node.
            right_caps (Numpy array of shape [n_right_caps]): Capacities of each right node.
            node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
            edge_weights (Numpy array of shape [n_left_dmds, n_right_caps]): Weight matrix for edges between left and right nodes.
        """
        super().__init__()
        self.graph_id = graph_id
        # Initialize the graph with given args
        self.left_dmds = left_dmds
        self.right_caps = right_caps
        self.node_adj = node_adj
        self.edge_weights = edge_weights

    #@staticmethod
    def get_edge_adj(node_adj):
        """ Obtain edge adjacency matrix from node adjacency matrix
        Args:
            node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
        Returns:
            edge_adj (Numpy array of shape [n_edges, n_edges]): Edge adjacency matrix for all n_edges
        """
        edges = []
        for row in range(len(node_adj)):
            for col in range(len(node_adj[0])):
                if node_adj[row][col] == 1:
                    edges.append({'left': row, 'right': col})

        n_edges = len(edges)
        edge_adj = np.zeros((n_edges, n_edges))

        for i in range(n_edges):
            for j in range(n_edges):
                if (edges[j]["left"] == edges[i]["left"] 
                    or edges[j]["right"] == edges[i]["right"]):
                    edge_adj[i][j]=1
                    
        return edge_adj

    #@staticmethod
    def compute_opt_match_sol(self):
        """ Compute optimal match solution that maximizes total weight
        Args:
            node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
            edge_weights (Numpy array of shape [n_left_dmds, n_right_caps]): Weight matrix for edges between left and right nodes.
        Returns:
            opt_match (Numpy array of shape [n_left_dmds, n_right_caps]): Optimal match that maximizes total weight. 
        """
        return BipMatchSolver.solve_max_bip_match_opt(
            self.node_adj, 
            self.edge_weights, 
            self.left_dmds, 
            self.right_caps, 
            left_all=False
        )
        
    #@staticmethod ask why
    def compute_greedy_match_sol(self):
        return BipMatchSolver.solve_max_bip_match_greedy(
            self.node_adj, 
            self.edge_weights, 
            self.left_dmds, 
            self.right_caps, 
            left_all=False
        )
        





