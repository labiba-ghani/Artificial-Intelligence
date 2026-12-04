"""
Lab 10 - Section 2.6: Batch gradient descent, plotting the fit and predictions.
"""
import copy
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")                      # save plots to files (no window needed)
import matplotlib.pyplot as plt


def load_data(path="ex1data1.txt"):
    data = np.loadtxt(path, delimiter=",")
    return data[:, 0], data[:, 1]


def compute_cost(x, y, w, b):
    m = x.shape[0]
    return (1 / (2 * m)) * np.sum((np.dot(x, w) + b - y) ** 2)


def compute_gradient(x, y, w, b):
    m = x.shape[0]
    yp = np.dot(x, w) + b
    dj_db = (1 / m) * np.sum(yp - y)
    dj_dw = (1 / m) * np.sum((yp - y) * x)
    return dj_dw, dj_db


def gradient_descent(x, y, w_in, b_in, cost_function, gradient_function,
                     alpha, num_iters):
    """Batch gradient descent: w := w - alpha*dJ/dw ; b := b - alpha*dJ/db"""
    J_history, w_history = [], []
    w = copy.deepcopy(w_in)
    b = b_in

    for i in range(num_iters):
        dj_dw, dj_db = gradient_function(x, y, w, b)
        w = w - alpha * dj_dw              # simultaneous update
        b = b - alpha * dj_db

        if i < 100000:
            J_history.append(cost_function(x, y, w, b))
        if i % math.ceil(num_iters / 10) == 0:
            w_history.append(w)
            print(f"Iteration {i:4}: Cost {float(J_history[-1]):8.2f} ")

    return w, b, J_history, w_history


if __name__ == "__main__":
    x_train, y_train = load_data()

    # Run gradient descent
    initial_w, initial_b = 0.0, 0.0
    iterations, alpha = 1500, 0.01
    w, b, J_hist, _ = gradient_descent(x_train, y_train, initial_w, initial_b,
                                       compute_cost, compute_gradient,
                                       alpha, iterations)
    print("w,b found by gradient descent:", w, b)
    # Expected: 1.16636235  -3.63029143940436

    # Predictions on the whole training set
    m = x_train.shape[0]
    predicted = np.zeros(m)
    for i in range(m):
        predicted[i] = w * x_train[i] + b

    # Plot 1: linear fit
    plt.figure()
    plt.plot(x_train, predicted, c="b")
    plt.scatter(x_train, y_train, marker="x", c="r")
    plt.title("Profits vs. Population per city")
    plt.ylabel("Profit in $10,000")
    plt.xlabel("Population of City in 10,000s")
    plt.savefig("linear_fit.png", dpi=150)

    # Plot 2: cost should decrease every iteration
    plt.figure()
    plt.plot(J_hist)
    plt.title("Cost J(w,b) vs. iteration")
    plt.xlabel("Iteration")
    plt.ylabel("Cost")
    plt.savefig("cost_history.png", dpi=150)

    # Predictions for new cities
    predict1 = 3.5 * w + b
    print("For population = 35,000, we predict a profit of $%.2f" % (predict1 * 10000))
    predict2 = 7.0 * w + b
    print("For population = 70,000, we predict a profit of $%.2f" % (predict2 * 10000))
    # Expected: $4519.77 and $45342.45
