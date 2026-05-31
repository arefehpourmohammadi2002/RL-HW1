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

        # Generate a graph dataset according to configuration file
        graph_creator = BipGraphSet(data_cfg_file)
        self.file = graph_creator.generate_graph_set(ask_update, update_default)

    def sample_data(self, n_samples=1):
        """ Randomly sample graphs from the dataset
        Args:
            n_samples (int): Number of required graph samples.
        Returns:
            batch_sample_ids (list of int): IDs of sampled graphs.
        """
        
        objects = []
        with open(self.file, "rb") as openfile:
            while True:
                try:
                    objects.append(load(openfile))
                except EOFError:
                    break
        
        indices = np.random.randint(0, len(objects), size=n_samples)
        batch_sample_ids = [objects[i] for i in indices]

        return batch_sample_ids


# --------------------------------------------------- #
if __name__ == "__main__":
    parser = argparse.ArgumentParser("Exp with bipartite graphs")
    parser.add_argument("-n", "--n_samples", default=2, type=int, help="n_samples") 
    parser.add_argument("-a", "--ask_update", action="store_true", help="ask_update")  
    parser.add_argument("-u", "--update_default", action="store_true", help="update_default")  
    args = parser.parse_args()
    print(args)  
    
    match_play = MatchPlay("data/GraphConf.json", 
                   args.ask_update, args.update_default)
    batch_sample_ids = match_play.sample_data(args.n_samples)
    
    compare_data = []
    for i in range(args.n_samples):

        match_sol_opt, obj_val_opt, is_feasible_opt = batch_sample_ids[i].compute_opt_match_sol()
        new_data = {'category': 'obj_val_opt', 'value': obj_val_opt}
        
        match_sol_greedy, obj_val_greedy, is_feasible_greedy = batch_sample_ids[i].compute_greedy_match_sol()
        new_data1 = {'category': 'obj_val_greedy','value': obj_val_greedy}

        compare_data.append(new_data)
        compare_data.append(new_data1)

    df = pd.DataFrame(compare_data)

    sns.barplot(x='category', y='value', data= df, estimator=np.mean, palette="magma")
    plt.savefig("comparison_plot.pdf", format="pdf")
    plt.show()
    



