import os
import pickle
import numpy as np
import json
from graphs.bip_graph import BipGraph

class BipGraphSet:
    """
    This class generates a set of bipartite graphs and pickles them into a data file.

    Attributes:
        n_graphs (int): Number of bipartite graphs to be generated.
        n_nodes (list of 2 elements): Numbers of left and right nodes in bipartite graphs.
        dmd_range (list of 2 elements): Min and max bounds of demands.
        cap_range (list of 2 elements): Min and max bounds of capacities.
        weight_range (list of 2 elements): Min and max bounds of edge weights.
        conn_prob (float): Connection probability between a left node and a right node.
        graphs (list): List of BipGraph objects.
        graph_set_file (str): Pickle filename for bipartite graphs (including subpath relative to project root).
    """
    def __init__(self, cfg_file):
        """ Extract configurations for generation of bipartite graphs and initialize settings for the data file
        Args:
            cfg_file (str): Configuration file for generation of bipartite graphs (including subpath relative to project root).
        """
        super().__init__()

        with open(cfg_file, 'r') as file:
            cnf = json.load(file)

        self.graphs = []
        self.graph_set_file =  "data/sets/graph.pkl"

        self.n_graphs = cnf.get("n_graphs")
        if self.n_graphs is None:
            self.n_graphs = np.random.randint(1, 10)

        self.n_nodes = cnf.get("n_nodes")
        if self.n_nodes is None:
            self.n_nodes = [np.random.randint(10, 100), np.random.randint(10, 100)]

        self.dmd_range = cnf.get("dmd_range")
        if self.dmd_range is None:
            self.dmd_range = [
                np.random.randint(5, 50), 
                np.random.randint(5, 50)]
        
        self.cap_range = cnf.get("cap_range")
        if self.cap_range is None:
            self.cap_range = [
                np.random.randint(6, 50), 
                np.random.randint(6, 50)]
        
        self.weight_range = cnf.get("weight_range")
        if self.weight_range is None:
            self.weight_range = [
                np.random.randint(2, 5),
                np.random.randint(10, 20)]
        
        self.conn_prob = cnf.get("conn_prob")
        if self.conn_prob is None:
            self.conn_prob = 0.5 #### why it is used for 

    def generate_graph_set(self, ask_update=False, update_default=False):
        """ Generate a graph set according to configurations
        Args:
            left_dmds (Numpy array of shape [n_left_dmds]): Demands of each left node.
            right_caps (Numpy array of shape [n_right_caps]): Capacities of each right node.
            node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
            edge_weights (Numpy array of shape [n_left_dmds, n_right_caps]): Weight matrix for edges between left and right nodes.
        """
        if os.path.exists(self.graph_set_file):
            answer  = "N"
            if ask_update:
                answer = input("Do you wanna update the configuration file? Y/N")

            if answer == "Y" or update_default:
                pass

        with open(self.graph_set_file, 'wb') as file:
            for _ in range(self.n_graphs):
                left_dms = np.random.randint(
                    self.dmd_range[0], self.dmd_range[1], size=self.n_nodes[0])

                right_cpas = np.random.randint(
                    self.cap_range[0], self.cap_range[1], size = self.n_nodes[1])

                node_adj = np.random.randint(
                    0, 2, size = (self.n_nodes[0], self.n_nodes[1]))

                edge_weights = (
                    np.random.randint(
                        self.weight_range[0], 
                        self.weight_range[1], 
                        size=(self.n_nodes[0], self.n_nodes[1])
                        ) 
                                * node_adj)

                graph_id = np.random.randint(1, 100000)

                BG = BipGraph(
                    graph_id, node_adj, edge_weights, left_dms, right_cpas)
                self.graphs.append(BG)
                pickle.dump(BG, file)
        
        return self.graph_set_file





