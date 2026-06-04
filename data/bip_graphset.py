import os
import pickle
import numpy as np
import json
from graphs.bip_graph import BipGraph
import yaml

class BipGraphSet:
    """
    This class generates a set of bipartite graphs and pickles them into a data file.

    Attributes:
        n_graphs (int): Number of bipartite graphs to be generated.
        n_nodes (list of 2 elements): Numbers of left and right nodes in bipartite graphs. 
                                    I changed it to be interpreted such that the number of nodes is sampled from the a normal distribution that its mean is provided.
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

        self.cfg_file = cfg_file

        with open(cfg_file, 'r') as file:
            self.cnf = json.load(file)

        self.graphs = []
 
        self.graph_set_file = ["data/sets/graph.pkl", "data/sets/graph.yaml"]
        self.which_format = np.random.randint(0,2)
        
        self.n_graphs = self.cnf.get("n_graphs")
        if self.n_graphs is None:
            self.n_graphs = np.random.randint(1, 10)

        self.n_nodes = self.cnf.get("n_nodes")
        if self.n_nodes is None:
            self.n_nodes = [
            int(np.clip(np.random.normal(loc=10, scale=3), a_min=1, a_max=None)),
            int(np.clip(np.random.normal(loc=10, scale=3), a_min=1, a_max=None))
            ]

        self.dmd_range = self.cnf.get("dmd_range")
        if self.dmd_range is None:
            self.dmd_range = [
                int(np.clip(np.random.logistic(loc=29, scale=9), a_min=1, a_max=None)), 
                int(np.clip(np.random.logistic(loc=100, scale=15),  a_min=1, a_max=None))]
        
        self.cap_range = self.cnf.get("cap_range")
        if self.cap_range is None:
            self.cap_range = [
                int(np.clip(np.random.logistic(loc=3, scale=1), a_min=1, a_max=None)), 
                int(np.clip(np.random.logistic(loc=30, scale=10), a_min=1, a_max=None))]
        
        self.weight_range = self.cnf.get("weight_range")
        if self.weight_range is None:
            self.weight_range = [
                int(np.clip(np.random.randint(2, 5), a_min=1, a_max=None)),
                int(np.clip(np.random.randint(10, 20), a_min=1, a_max=None))]
        
        self.conn_prob = self.cnf.get("conn_prob")
        if self.conn_prob is None:
            self.conn_prob = np.random.randint(1, 100) // 100 

    def change_cnf_file(self, answer):
        
        with open(self.cfg_file, "w") as file:
            print("HHHER")
            if answer == "Y":

                what_change = input("what do you wanna change ")

                if what_change == "n_graphs":
                    self.n_graphs = int(np.clip(int(input("Enter number of graphs ")), a_min=1, a_max=None))
                    

                if what_change == "n_nodes":
                    self.n_nodes[0] = int(np.clip(int(input("Enter number of left nodes ")), a_min=1, a_max=None))
                    self.n_nodes[1] = int(np.clip(int(input("Enter number of right nodes ")), a_min=1, a_max=None))
                    
                
                if what_change == "dmd_range":
                    self.dmd_range[0] = int(np.clip(int(input("Enter minimum demand ")), a_min=1, a_max=None))
                    self.dmd_range[1] = int(np.clip(int(input("Enter maximum demand ")), a_min=1, a_max=None))
                    

                if what_change == "cap_range":
                    self.cap_range[0] = int(np.clip(int(input("Enter minimum capacity ")), a_min=1, a_max=None))
                    self.cap_range[1] = int(np.clip(int(input("Enter maximum capacity ")), a_min=1, a_max=None))
                
                if what_change == "weight_range":
                    self.weight_range[0] = int(np.clip(int(input("Enter minimum edge weight ")), a_min=1, a_max=None))
                    self.weight_range[1] = int(np.clip(int(input("Enter maximum edge weight ")), a_min=1, a_max=None))
                
                if what_change == "conn_prob":
                    self.conn_prob = float(np.clip(float(input("Enter connection probability ")), a_min=0, a_max=None))
                
                else: 
                    print("you must choose one of the following:" \
                        "conn_prob, cap_range, weight_range, dmd_range, n_nodes, n_graphs")
            
            else:
                print("HERE!")
                feature = np.random.randint(0, 6)
                if feature == 0:
                    self.n_graphs = int(np.random.randint(1, 10))

                if feature == 1:
                    self.n_nodes = [int(np.clip(int(np.random.normal(loc=10, scale=3)), a_min=1, a_max=None)), 
                                    int(np.clip(int(np.random.normal(loc=10, scale=3)), a_min=1, a_max=None))]

                if feature == 2:
                    self.dmd_range = [
                    int(np.clip(np.random.logistic(loc=29, scale=9), a_min=1, a_max=None)), 
                    int(np.clip(np.random.logistic(loc=100, scale=15), a_min=1, a_max=None))]

                if feature == 3:
                    self.cap_range = [
                    int(np.clip(np.random.logistic(loc=3, scale=10), a_min=1, a_max=None)), 
                    int(np.clip(np.random.logistic(loc=30, scale=10), a_min=1, a_max=None))]

                if feature == 4:
                    self.weight_range = [
                    int(np.clip(np.random.randint(2, 5), a_min=1, a_max=None)),
                    int(np.clip(np.random.randint(10, 20), a_min=1, a_max=None))]
                
                if feature == 5:
                    self.conn_prob = float(np.random.randint(1, 100) // 100)
            
            self.cnf["n_graphs"] = self.n_graphs
            self.cnf["n_nodes"] = self.n_nodes
            self.cnf["dmd_range"] = self.dmd_range
            self.cnf["cap_range"] = self.cap_range
            self.cnf["weight_range"] = self.weight_range
            self.cnf["conn_prob"] = self.conn_prob

            with open(self.cfg_file, "w") as file:
                json.dump(self.cnf, file, indent=4)

    def generate_graph_set(self, ask_update=False, update_default=False):
        """ Generate a graph set according to configurations
        Args:
            left_dmds (Numpy array of shape [n_left_dmds]): Demands of each left node.
            right_caps (Numpy array of shape [n_right_caps]): Capacities of each right node.
            node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
            edge_weights (Numpy array of shape [n_left_dmds, n_right_caps]): Weight matrix for edges between left and right nodes.
        """
        if os.path.exists(self.cfg_file):
            answer  = "N"
            if ask_update:
                answer = input("Do you wanna update the configuration file? Y/N ")

            if answer == "Y" or update_default:
                self.change_cnf_file(answer)
        
        file_mode = 'wb' if self.which_format == 0 else 'w'
        with open(self.graph_set_file[self.which_format], file_mode) as file:
            
            for _ in range(self.n_graphs):
                self.n_nodes = [int(np.clip(np.random.normal(loc=self.n_nodes[0], scale=0.5), a_min=1, a_max=None)),
                                int(np.clip(np.random.normal(loc=self.n_nodes[1], scale=0.5), a_min=1, a_max=None))]
                                
                left_dms = np.random.randint(
                    self.dmd_range[0], self.dmd_range[1], size=self.n_nodes[0])

                right_cpas = np.random.randint(
                    self.cap_range[0], self.cap_range[1], size = self.n_nodes[1])

                node_adj = np.zeros((self.n_nodes[0], self.n_nodes[1]))

                for i in range(self.n_nodes[0]):
                    for j in range(self.n_nodes[1]):
                        chance = np.random.randint(0,100) / 100
                        if chance < self.conn_prob:
                            node_adj[i][j] = 1

                edge_weights = (
                    np.random.randint(
                        self.weight_range[0], 
                        self.weight_range[1], 
                        size=(self.n_nodes[0], self.n_nodes[1])
                        ) * node_adj)

                graph_id = np.random.randint(1, 100000)

                BG = BipGraph(
                    graph_id, node_adj, edge_weights, left_dms, right_cpas)
                
                self.graphs.append(BG)

                if self.which_format == 0:
                    pickle.dump(BG, file)
        
            if self.which_format != 0:
                yaml.dump(self.graphs, file, default_flow_style=False)
        
        return self.graph_set_file, self.which_format





