"""
Lab 10 - Exercise 1: compute_cost
J(w,b) = 1/(2m) * sum_{i=0}^{m-1} (f_wb(x_i) - y_i)^2,   f_wb(x) = w*x + b
"""
import numpy as np


def load_data(path="ex1data1.txt"):
    data = np.loadtxt(path, delimiter=",")
    return data[:, 0], data[:, 1]          # x_train (population), y_train (profit)


# UNQ_C1
def compute_cost(x, y, w, b):
    """
    Computes the cost function for linear regression.

    Args:
        x (ndarray): Shape (m,) population of cities
        y (ndarray): Shape (m,) actual profits
        w, b (scalar): model parameters
    Returns:
        total_cost (float)
    """
    m = x.shape[0]
    total_cost = 0

    
    
    for i in range(m):
        f_wb = w * x[i] + b                 # prediction for example i
        total_cost += (f_wb - y[i]) ** 2    # squared error for example i
    total_cost = total_cost / (2 * m)

    # Vectorised equivalent:
    # total_cost = (1 / (2 * m)) * np.sum((np.dot(x, w) + b - y) ** 2)
    
    return total_cost


if __name__ == "__main__":
    x_train, y_train = load_data()
    print("Shape of x_train:", x_train.shape, "| shape of y_train:", y_train.shape)

    cost = compute_cost(x_train, y_train, 2, 1)
    print(type(cost))
    print(f"Cost at initial w: {cost:.3f}")      # Expected: 75.203
