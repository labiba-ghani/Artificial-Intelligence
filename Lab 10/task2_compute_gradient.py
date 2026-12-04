"""
Lab 10 - Exercise 2: compute_gradient
dJ/dw = 1/m * sum (f_wb(x_i) - y_i) * x_i
dJ/db = 1/m * sum (f_wb(x_i) - y_i)
"""
import numpy as np


def load_data(path="ex1data1.txt"):
    data = np.loadtxt(path, delimiter=",")
    return data[:, 0], data[:, 1]


# UNQ_C2
def compute_gradient(x, y, w, b):
    """
    Computes the gradient for linear regression.

    Args:
        x (ndarray): Shape (m,) population of cities
        y (ndarray): Shape (m,) actual profits
        w, b (scalar): model parameters
    Returns:
        dj_dw (scalar): gradient of the cost w.r.t. w
        dj_db (scalar): gradient of the cost w.r.t. b
    """
    m = x.shape[0]
    dj_dw = 0
    dj_db = 0

    
    # Loop version (matches the exercise description)
    for i in range(m):
        f_wb = w * x[i] + b                 # prediction for example i
        err = f_wb - y[i]                   # error for example i
        dj_db += err                        # dJ/db contribution
        dj_dw += err * x[i]                 # dJ/dw contribution
    dj_dw = dj_dw / m
    dj_db = dj_db / m

    # Vectorised equivalent:
    # yp = np.dot(x, w) + b
    # dj_db = np.sum(yp - y) / m
    # dj_dw = np.sum((yp - y) * x) / m
    ### END CODE HERE ###
    return dj_dw, dj_db


if __name__ == "__main__":
    x_train, y_train = load_data()

    dj_dw, dj_db = compute_gradient(x_train, y_train, 0, 0)
    print("Gradient at initial w, b (zeros):", dj_dw, dj_db)
    # Expected: -65.32884975  -5.83913505154639

    dj_dw, dj_db = compute_gradient(x_train, y_train, 0.2, 0.2)
    print("Gradient at test w, b:", dj_dw, dj_db)
    # Expected: -47.41610118  -4.007175051546391
