import numpy as np
from scipy.optimize import milp
from scipy import optimize


class BipMatchSolver:
    """
    This class solves weighted matching of the bipartite graph.
    """

    @staticmethod
    def knapsack(weight, values, weight_item):
        
        value_matrix = np.zeros((weight + 1, len(values)))
        
        for i in range(weight + 1):
            if i >= weight_item[0]:
                value_matrix[i][0] = values[0]
        
        for i in range(1, weight+1):
            for j in range(1, len(values)):
                value_matrix[i][j] = max(
                    value_matrix[i][j-1], 
                    value_matrix[i-weight_item[j]][j-1] + values[j] if weight_item[j] <= i else 0
                    )
        
        choosen_items = []

        i = weight
        j = len(values)-1

        while i >= 1 and j >= 0:
            if j == 0 and value_matrix[i][j] != 0:
                choosen_items.append(0)
            elif value_matrix[i][j] != value_matrix[i][j-1]:
                choosen_items.append(j)
                i = i-weight_item[j]
            j = j-1
              
        return choosen_items

    @staticmethod
    def solve_max_bip_match_greedy(node_adj, edge_weights, left_dmds=None, right_caps=None, left_all=False):
        """ Obtain a greedy solution to the maximum weighted matching of the bipartite graph.
        Args:
            left_dmds (Numpy array of shape [n_left_dmds]): Demands of each left node.
            right_caps (Numpy array of shape [n_right_caps]): Capacities of each right node.
            node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
            edge_weights (Numpy array of shape [n_left_dmds, n_right_caps]): Weight matrix for edges between left and right nodes.
            left_all (Boolean): Whether all left_dmds should be fulfilled completely or not.
        Returns:
            match_sol (Numpy array of shape [n_left_dmds, n_right_caps]):
                Match solution obtained by a greedy algorithm aiming to maximizes total weight.
            obj_val (float): Objective value of solution.
            is_feasible: Whether a feasible solution exists or not.
        """
        temp = edge_weights.copy()
        match_sol = np.zeros((edge_weights.shape[0], edge_weights.shape[1]))
        obj_val = 0 
        
        for i in range(node_adj.shape[1]):
            i_th_connected_clients = BipMatchSolver.knapsack(
                right_caps[i], temp[:, i], left_dmds)

            temp[i_th_connected_clients, :] = 0
            match_sol[i_th_connected_clients, i] = 1
            obj_val += sum(edge_weights[i_th_connected_clients,i])
            
        is_feasible = (np.all(temp == 0) and obj_val != 0)

        if not is_feasible:
            match_sol = np.zeros(match_sol.shape)
            obj_val = 0
        
        return match_sol, obj_val, is_feasible

    @staticmethod
    def solve_max_bip_match_opt(node_adj, edge_weights, left_dmds=None, right_caps=None, left_all=False):
        """ Obtain the optimal solution to the maximum weighted matching of the bipartite graph.
        Args:
            left_dmds (Numpy array of shape [n_left_dmds]): Demands of each left node.
            right_caps (Numpy array of shape [n_right_caps]): Capacities of each right node.
            node_adj (Numpy array of shape [n_left_dmds, n_right_caps]): Adjacency matrix between left and right nodes.
            edge_weights (Numpy array of shape [n_left_dmds, n_right_caps]): Weight matrix for edges between left and right nodes.
            left_all (Boolean): Whether all left_dmds should be fulfilled completely or not
        Returns:
            match_sol (Numpy array of shape [n_left_dmds, n_right_caps]): Match solution that maximizes total weight.
            obj_val (float): Objective value of solution.
            is_feasible: Whether a feasible solution exists or not.

        """
        c = (-1 * edge_weights).flatten()
        integrality = np.ones(len(c), dtype=int)
        
        lb = np.zeros(len(c))
        ub = node_adj.flatten()
        bounds = optimize.Bounds(lb, ub)

        A = np.zeros((len(left_dmds), len(c)))
        for r in range(len(left_dmds)):
            A[r, r*len(right_caps):(r+1)*len(right_caps)] = 1
        
        B = np.zeros((len(right_caps), len(c)))
        for r in range(len(right_caps)):
            for i in range(len(left_dmds)):
                col = r + len(right_caps)*(i)
                B[r, col] = left_dmds[i]
        
        constraints = [
            optimize.LinearConstraint(A, lb=1, ub=1),
            optimize.LinearConstraint(B, lb=0, ub=right_caps)
        ]              
        
        res = milp(
            c=c, constraints=constraints, integrality= integrality, bounds=bounds)
        
        match_sol = np.zeros((len(left_dmds), len(right_caps)))
        obj_val = 0
        is_feasible = res.success

        if res.success:
            for i in range(len(c)):
                if res.x[i] == 1:
                    obj_val += c[i]

            match_sol=res.x.reshape(len(left_dmds), len(right_caps)) 
            obj_val = obj_val * -1

        return match_sol, obj_val, is_feasible


# node_adj = np.array([[1,1],[1,0],[0,0]])
# edge_weights = np.array([[5,3],[4,0],[0,2]])
# left_dmds = [2, 3, 5]
# right_caps = [4, 5]

'''In this case greedy is_feasible = true and the optimal = false 
   NOTE: I assumed that the is node_adj[i][j] = 0 so the edge_weight[i][j] is.'''

# node_adj = np.array([[0,0],[0,0],[0,0]])
# edge_weights = np.array([[0,0],[0,0],[0,0]])
# left_dmds = [0, 0, 0]
# right_caps = [4, 5]

node_adj = np.array([[1,1],[1,0],[1,0]])
edge_weights = np.array([[10,1],[2,0],[2,0]])
left_dmds = [3, 2, 2]
right_caps = [4, 5]

match_sol, obj_val, is_feasible = BipMatchSolver.solve_max_bip_match_greedy(node_adj, edge_weights, left_dmds, right_caps)
print(match_sol, obj_val, is_feasible)

# print("----------------------------------------------------")

match_sol, obj_val, is_feasible = BipMatchSolver.solve_max_bip_match_opt(node_adj, edge_weights, left_dmds, right_caps)
print(match_sol, obj_val, is_feasible)
