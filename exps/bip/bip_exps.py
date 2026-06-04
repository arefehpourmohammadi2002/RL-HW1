import sys
from os.path import dirname, abspath
import seaborn as sns
import pandas as pd

d = dirname(dirname(dirname(abspath(__file__))))
sys.path.append(d)  # NOTE: add root to PYTHONPATH

from data.bip_graphset import BipGraphSet
import argparse
import numpy as np
from pickle import load
from yaml import unsafe_load
import matplotlib.pyplot as plt


class MatchPlay:
    """
    This class defines a bipartite graph, where the left nodes have service demands and
    right nodes have service capacities.

    Attributes:
        dataset (list): List of bipartite graph objects.
    """

    def __init__(self, data_cfg_file, ask_update=False, update_default=False):
        """ Initialize an experiment class with bipartite graphs
        Args:
            data_cfg_file (str): Configuration file for generation of bipartite graphs (including subpath relative to project root).
            ask_update (Boolean): If data file exists, whether or not ask user to update the file or not.
            update_default (Boolean): If user is not asked, whether or not to update the file.
        """
        super().__init__()

        graph_creator = BipGraphSet(data_cfg_file)
        self.dataset, self.index = graph_creator.generate_graph_set(ask_update, update_default)

    def sample_data(self, n_samples=10):
        """ Randomly sample graphs from the dataset
        Args:
            n_samples (int): Number of required graph samples.
        Returns:
            batch_samples (list of int): IDs of sampled graphs.
        """
        objects = []
        if self.index == 0:
            with open(self.dataset[self.index], "rb") as openfile:
                while True:
                    try:
                        objects.append(load(openfile))
                    except EOFError:
                        break

        else:
            with open("data/sets/graph.yaml", "r") as openfile:
                objects = unsafe_load(openfile)
        
        indices = np.random.randint(0, len(objects), size=n_samples)
        batch_samples = [objects[i] for i in indices]

        return batch_samples


# --------------------------------------------------- #
if __name__ == "__main__":
    parser = argparse.ArgumentParser("Exp with bipartite graphs")
    parser.add_argument("-n", "--n_samples", default=5, type=int, help="n_samples") 
    parser.add_argument("-a", "--ask_update", action="store_true", help="ask_update")  
    parser.add_argument("-u", "--update_default", action="store_true", help="update_default")  
    args = parser.parse_args()
    print(args)  
    
    match_play = MatchPlay("data/GraphConf.json", 
                   args.ask_update, args.update_default)
    batch_sample_ids = match_play.sample_data(args.n_samples)

    compare_data = []
    for i in range(args.n_samples):
        left_all=False

        match_sol_opt, obj_val_opt, is_feasible_opt = batch_sample_ids[i].compute_opt_match_sol(left_all)
        new_data_opt = {'category': 'obj_val_opt', 'value': obj_val_opt, 'nodes_number': (match_sol_opt.shape[0] + match_sol_opt.shape[1])}

        match_sol_gurobi, obj_val_gurobi, is_feasible_gurobi = batch_sample_ids[i].solve_max_bip_match_gurobi(left_all)
        new_data_gurobi = {'category': 'obj_val_gurobi', 'value': obj_val_gurobi, 'nodes_number': (match_sol_gurobi.shape[0] + match_sol_gurobi.shape[1])}
        
        match_sol_greedy, obj_val_greedy, is_feasible_greedy = batch_sample_ids[i].compute_greedy_match_sol(left_all)
        new_data_greedy = {'category': 'obj_val_greedy', 'value': obj_val_greedy, 'nodes_number': (match_sol_greedy.shape[0] + match_sol_greedy.shape[1])}

        compare_data.append(new_data_opt)
        compare_data.append(new_data_gurobi)
        compare_data.append(new_data_greedy)
    
    df = pd.DataFrame(compare_data)
    print(df)
    sns.set_theme(style="whitegrid")
    sns.barplot(x="category", y="value", data=df, estimator=np.mean, palette="mako")
    plt.savefig("comparison_plot.pdf", format="pdf")
    plt.close()

    sns.set_theme(style="ticks")  
    sns.pointplot(
        x="nodes_number",
        y="value",
        data=df,
        hue="category",
        dodge=0.09,               
        linestyles=["-", "-.", "-"], 
        markers=["D", "o", "s"], 
        estimator=np.mean,
        palette="crest",
        errorbar=None,          
    )
    sns.despine()  
    plt.savefig("node_plot.pdf", format="pdf")
    plt.close()
        






