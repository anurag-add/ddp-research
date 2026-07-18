#!/usr/bin/env python
# coding: utf-8
import gurobipy
from gurobipy import Model, GRB
import numpy as np
import pandas as pd
import math

n = 1 #number of type of adverseries
m = 3 #total houses
d = 2 #houses in single patrol
totr = math.comb(m,d)*math.factorial(d)
largenum = 1000000 #large number for constraints
#print(totr) #total patrol routes (order matters)

df = pd.read_excel(r'C:\Users\anura\Downloads\DOBSS\DOBSS Matrix.xlsx')
#print(df.shape)
Rij = df.iloc[:, 2:5].values  
Cij = df.iloc[:, 5:8].values 
print("Rij Matrix",Rij)
print("Cij Matrix",Cij)

model = Model("DOBSS_MILP")
num_X = Rij.shape[0]  #6
num_Q = Rij.shape[1]  #3

X = range(num_X)  
Q = range(num_Q)  


#decision variables q and z, use to find x, a is also DV but no use?
q = model.addVars(Q, vtype=GRB.BINARY, name="q")
z = model.addVars(X,Q, name="z", vtype='C', lb=0, ub=1) 
a = model.addVar(vtype=GRB.CONTINUOUS, name="a")
x = model.addVars(X, vtype=GRB.CONTINUOUS, lb=0.0, ub=1.0, name="x")

model.setObjective(gurobipy.quicksum(Rij[i][j] * z[i, j] for i in X for j in Q),GRB.MAXIMIZE)

# Add constraints
model.addConstr(gurobipy.quicksum(x[i] for i in X) == 1, name="sum_x")
model.addConstr(gurobipy.quicksum(q[j] for j in Q) == 1, name="sum_q")

for i in X:
    for j in Q:
        model.addConstr(z[i, j] <= x[i], name=f"z_le_x_{i}_{j}")
        model.addConstr(z[i, j] <= q[j], name=f"z_le_q_{i}_{j}")
        model.addConstr(z[i, j] >= x[i] - (1 - q[j]), name=f"z_ge_x_q_{i}_{j}")
        model.addConstr(z[i, j] >= 0, name=f"z_ge_0_{i}_{j}")

# Inequality constraints: 0 ≤ a - ∑_i C_ij * x_i ≤ (1 - q_j) * M
for j in Q:
    sum_cx = gurobipy.quicksum(Cij[i][j] * x[i] for i in X)
    model.addConstr((a - sum_cx) >= 0, name=f"ineq1_{j}")
    model.addConstr((a - sum_cx) <= (1 - q[j]) * largenum, name=f"ineq2_{j}")

# Solve the model
model.optimize()

# Output results
if model.status == GRB.OPTIMAL:
    print(f"\nOptimal Objective Value: {model.objVal:.4f}")
    print(f"a = {a.X:.4f}")
    print("\nSelected x_i values:")
    for i in X:
        print(f"x[{i}] = {x[i].X:.4f}")
    print("\nSelected q_j values:")
    for j in Q:
        print(f"q[{j}] = {q[j].X}")
else:
    print("No optimal solution found.")

print("runtime for model", model.Runtime)
print("Testing other strategies")
#Testing other strategies  
xopt = np.zeros(num_X)  # Initialize xopt array
zopt = np.zeros((num_X, num_Q))  # Initialize zopt array
# Store the optimal values of x[i] in xopt
for i in X:
        xopt[i] = x[i].X
for i in X:
    for j in Q:
        zopt[i, j] = z[i, j].X
#print(xopt)
#print(zopt)

# cannot test strategies effectively with z, need to input x, find optimal q, then compute
u = 1/3
xtry = np.array([0,u,0,u,0,u])  # Example xtry vector with equal distribution
print(xtry)
coeffs = [sum(Cij[i][j] * xtry[i] for i in X) for j in Q]

#optimization problem to determine adversary strategy Q for every xtry strategy by defender
# Model
mtry = gurobipy.Model("simple_q_lp")
# Variables: q_j ≥ 0
qnew = mtry.addVars(Q, vtype=GRB.CONTINUOUS, lb=0.0, name="q")
# Objective
mtry.setObjective(gurobipy.quicksum(coeffs[j] * qnew[j] for j in Q), GRB.MAXIMIZE)
# Constraint
mtry.addConstr(gurobipy.quicksum(qnew[j] for j in Q) == 1, "sum_q")
# Solve
mtry.optimize()


# Output
if mtry.status == GRB.OPTIMAL:
    print("Optimal value:", mtry.objVal)
    for j in Q:
        print(f"q[{j}] = {qnew[j].X:.4f}")
else:
    print("No optimal solution.")

print(xtry)
#print(qnew)
qnewvector = np.zeros(num_Q)  # Initialize qnew vector
for i in Q:
        qnewvector[i] = qnew[i].X
print(qnewvector)

result = sum(Rij[i][j] * xtry[i] * qnewvector[j] for i in range(len(x)) for j in range(len(q)))
print("Objective value for test strategy", result)

modelruntime = model.Runtime
print("runtime for model", model.Runtime)


