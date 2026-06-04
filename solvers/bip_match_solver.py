import numpy as np
from scipy.optimize import milp
from scipy import optimize
import math
import gurobipy as gp
from gurobipy import GRB

class BipMatchSolver:
    """
    This class solves weighted matching of the bipartite graph.
    """

    @staticmethod
    def knapsack(weight, values, weight_item):
        
        weight_item[weight_item == 0] = weight+10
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

            if j == 0:
                if value_matrix[i][j] != 0.0:
                    choosen_items.append(0)
            elif value_matrix[i][j] != value_matrix[i][j-1]:
                choosen_items.append(j)
                i = i-weight_item[j]
            j = j-1

        return choosen_items

    @staticmethod
    def solve_max_bip_match_greedy(node_adj, edge_weights, left_dmds=None, right_caps=None, left_all=True):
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

        is_feasible = True
        if left_all:    
            for i in range(temp.shape[0]):
                if sum(temp[i,:]) >= 1:
                    is_feasible = False

        if not is_feasible:
            match_sol = np.zeros(match_sol.shape)
            obj_val = 0
        
        return match_sol, obj_val, is_feasible

    @staticmethod
    def solve_max_bip_match_opt(node_adj, edge_weights, left_dmds=None, right_caps=None, left_all=True):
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

        lb = 0
        if left_all:
            lb = 1

        constraints = [
            optimize.LinearConstraint(A, lb=lb, ub=1),
            optimize.LinearConstraint(B, lb=0, ub=right_caps)
        ]            
        
        res = milp(
            c=c, constraints=constraints, integrality= integrality, bounds=bounds)
        
        match_sol = np.zeros((len(left_dmds), len(right_caps)))
        obj_val = 0
        is_feasible = res.success

        if res.success:
            for i in range(0, len(c)):
                if math.isclose(res.x[i], 1.0, abs_tol=0.000001):
                    obj_val += c[i]

            match_sol=res.x.reshape(len(left_dmds), len(right_caps)) 
            obj_val = obj_val * -1

        return match_sol, obj_val, is_feasible
    
    @staticmethod
    def solve_max_bip_match_gurobi(node_adj, edge_weights, left_dmds, right_caps, left_all=True):

        with gp.Env() as env, gp.Model("MILP_Solver", env=env) as gurobi_model:

            x = gurobi_model.addMVar(shape=node_adj.shape, vtype=GRB.BINARY, name="x")

            gurobi_model.addConstr(left_dmds @ x <= right_caps, name="no_more_than_capacities")

            gurobi_model.addConstr(x <= node_adj, name="0_<=_x_ij_<=_l_ij")

            if left_all:
                gurobi_model.addConstr(x.sum(axis=1) == 1, name="exactly_1_assignment")
            else:
                gurobi_model.addConstr(x.sum(axis=1) <= 1, name="no_more_than_one_assignment")


            gurobi_model.setObjective((edge_weights * x).sum(), GRB.MAXIMIZE)

            gurobi_model.optimize()

            is_feasible = False
            match_sol = np.zeros(shape=node_adj.shape)
            obj_val = 0

            if gurobi_model.Status == GRB.OPTIMAL:
                is_feasible = True
                match_sol = x.X
                obj_val = gurobi_model.ObjVal


            if gurobi_model.Status == GRB.OPTIMAL:
                print("\n--- Optimization Successful! ---")
                print(f"Optimal Total Profit: {gurobi_model.ObjVal}")
                print("Optimal Decision Matrix (x):")
                print(x.X) # .X retrieves the solved values as a NumPy array
            elif gurobi_model.Status == GRB.INFEASIBLE:
                print("\n[Error] The model is infeasible! Your constraints contradict each other.")
            else:
                print(f"\nOptimization ended with status: {gurobi_model.Status}")
        return match_sol, obj_val, is_feasible


        