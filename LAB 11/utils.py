import os
import urllib.request
import matplotlib.pyplot as plt
import numpy as np


def load_data(filename):
    # Auto-download classic ex2data1.txt / ex2data2.txt if missing locally
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    if not os.path.exists(filename):
        base_url = "https://raw.githubusercontent.com/jdwittenauer/ipython-notebooks/master/data/"
        fname = os.path.basename(filename)
        try:
            urllib.request.urlretrieve(base_url + fname, filename)
            print(f"Downloaded {filename}")
        except Exception as e:
            print(f"Could not download {fname}: {e}. Generating fallback data.")
            np.random.seed(42)
            if "ex2data1" in fname:
                X = np.random.uniform(30, 100, (100, 2))
                y = ((X[:, 0] + X[:, 1]) > 125).astype(float)
            else:
                X = np.random.uniform(-0.8, 1.0, (118, 2))
                y = ((X[:, 0] ** 2 + X[:, 1] ** 2) < 0.45).astype(float)
            return X, y

    data = np.loadtxt(filename, delimiter=",")
    X = data[:, :2]
    y = data[:, 2]
    return X, y


def map_feature(X1, X2):
    X1 = np.atleast_1d(X1)
    X2 = np.atleast_1d(X2)
    degree = 6
    out = []
    for i in range(1, degree + 1):
        for j in range(i + 1):
            out.append((X1 ** (i - j)) * (X2**j))
    return np.stack(out, axis=1)


def plot_data(X, y, pos_label="y=1", neg_label="y=0"):
    positive = y == 1
    negative = y == 0
    plt.plot(X[positive, 0], X[positive, 1], "k+", label=pos_label)
    plt.plot(X[negative, 0], X[negative, 1], "yo", label=neg_label)


def plot_decision_boundary(w, b, X, y):
    plot_data(X[:, 0:2], y)

    if X.shape[1] <= 2:
        plot_x = np.array([min(X[:, 0]), max(X[:, 0])])
        plot_y = (-1.0 / w[1]) * (w[0] * plot_x + b)
        plt.plot(plot_x, plot_y, c="b")
    else:
        u = np.linspace(-1, 1.5, 50)
        v = np.linspace(-1, 1.5, 50)
        z = np.zeros((len(u), len(v)))
        for i in range(len(u)):
            for j in range(len(v)):
                z[i, j] = 1 / (
                    1
                    + np.exp(
                        -(np.dot(map_feature(u[i], v[j]), w) + b)[0]
                    )
                )
        z = z.T
        plt.contour(u, v, z, levels=[0.5], colors="g")