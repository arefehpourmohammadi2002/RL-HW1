import gurobipy as gp
from gurobipy import GRB

try:
    # 1. Initialize the environment (this checks the license)
    env = gp.Env(empty=True)
    env.start()
    print('\n[SUCCESS] Gurobi environment initialized successfully!')
    
    # 2. Create a tiny dummy model to verify the solver engine works
    model = gp.Model('LicenseTest', env=env)
    x = model.addVar(name='x')
    model.setObjective(x, GRB.MAXIMIZE)
    model.optimize()
    
    print('\n' + '='*40)
    print('🎉 SUCCESS: Your Gurobi license is working perfectly in Python!')
    print('='*40 + '\n')

except gp.GurobiError as e:
    print('\n' + '='*40)
    print(f'❌ GUROBI ERROR: {e.message}')
    print('='*40 + '\n')
except Exception as e:
    print(f'\n❌ Unexpected Error: {e}')