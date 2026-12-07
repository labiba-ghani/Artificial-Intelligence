import math
import os
import urllib.request
import matplotlib.pyplot as plt
import numpy as np


# =========================================================
# HELPER FUNCTIONS (Replaces utils.py & auto-fetches data)
# =========================================================
def load_data(filename):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    if not os.path.exists(filename):
        base_url = "https://raw.githubusercontent.com/jdwittenauer/ipython-notebooks/master/data/"
        fname = os.path.basename(filename)
        try:
            urllib.request.urlretrieve(base_url + fname, filename)
            print(f"Downloaded {filename}")
        except Exception as e:
            print(f"Offline fallback for {fname}: {e}")
            np.random.seed(42)
            if "ex2data1" in fname:
                X = np.random.uniform(30, 100, (100, 2))
                y = ((X[:, 0] + X[:, 1]) > 125).astype(float)
            else:
                X = np.random.uniform(-0.8, 1.0, (118, 2))
                y = ((X[:, 0] ** 2 + X[:, 1] ** 2) < 0.45).astype(float)
            return X, y

    data = np.loadtxt(filename, delimiter=",")
    return data[:, :2], data[:, 2]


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
        plt.contour(u, v, z.T, levels=[0.5], colors="g")


# =========================================================
# PART 1: LOGISTIC REGRESSION (University Admission)
# =========================================================
X_train, y_train = load_data("data/ex2data1.txt")

print("First five elements in X_train:\n", X_train[:5])
print("First five elements in y_train:\n", y_train[:5])
print(f"X_train shape: {X_train.shape}, y_train shape: {y_train.shape}")

plot_data(X_train, y_train, pos_label="Admitted", neg_label="Not admitted")
plt.ylabel("Exam 2 score")
plt.xlabel("Exam 1 score")
plt.legend(loc="upper right")
plt.show()


# Exercise 1: Sigmoid function
def sigmoid(z):
    g = 1 / (1 + np.exp(-z))
    return g


print(f"sigmoid(0) = {sigmoid(0)}")
print("sigmoid([-1, 0, 1, 2]) =", sigmoid(np.array([-1, 0, 1, 2])))


# Exercise 2: Cost function for logistic regression
def compute_cost(X, y, w, b, *argv):
    m, n = X.shape
    z = np.zeros(m)
    for i in range(m):
        z[i] = np.dot(w, X[i]) + b
    g = sigmoid(z)
    loss = (-y * np.log(g)) - ((1 - y) * np.log(1 - g))
    total_cost = np.sum(loss) / m
    return total_cost


m, n = X_train.shape
print(
    "Cost at initial w and b (zeros): {:.3f}".format(
        compute_cost(X_train, y_train, np.zeros(n), 0.0)
    )
)
print(
    "Cost at test w and b (non-zeros): {:.3f}".format(
        compute_cost(X_train, y_train, np.array([0.2, 0.2]), -24.0)
    )
)


# Exercise 3: Gradient for logistic regression
def compute_gradient(X, y, w, b, *argv):
    m, n = X.shape
    dj_dw = np.zeros(w.shape)
    z = np.zeros(m)
    for i in range(m):
        z[i] = np.dot(w, X[i]) + b
    f = sigmoid(z)
    dj_db = np.sum(f - y) / m
    for i in range(w.shape[0]):
        dj_dw[i] = np.sum((f - y) * X[:, i]) / m
    return dj_db, dj_dw


dj_db, dj_dw = compute_gradient(X_train, y_train, np.zeros(n), 0.0)
print(f"dj_db at zeros: {dj_db}, dj_dw at zeros: {dj_dw.tolist()}")


# Gradient Descent
def gradient_descent(
    X, y, w_in, b_in, cost_function, gradient_function, alpha, num_iters, lambda_
):
    J_history = []
    w_history = []
    for i in range(num_iters):
        dj_db, dj_dw = gradient_function(X, y, w_in, b_in, lambda_)
        w_in = w_in - alpha * dj_dw
        b_in = b_in - alpha * dj_db

        if i < 100000:
            cost = cost_function(X, y, w_in, b_in, lambda_)
            J_history.append(cost)

        if i % math.ceil(num_iters / 10) == 0 or i == (num_iters - 1):
            w_history.append(w_in)
            print(f"Iteration {i:4}: Cost {float(J_history[-1]):8.2f}")

    return w_in, b_in, J_history, w_history


np.random.seed(1)
initial_w = 0.01 * (np.random.rand(2) - 0.5)
initial_b = -8
w, b, J_history, _ = gradient_descent(
    X_train,
    y_train,
    initial_w,
    initial_b,
    compute_cost,
    compute_gradient,
    alpha=0.001,
    num_iters=10000,
    lambda_=0,
)

plot_decision_boundary(w, b, X_train, y_train)
plt.ylabel("Exam 2 score")
plt.xlabel("Exam 1 score")
plt.legend(loc="upper right")
plt.show()


# Exercise 4: Predict
def predict(X, w, b):
    m, n = X.shape
    z = np.zeros(m)
    for i in range(m):
        z[i] = np.dot(w, X[i]) + b
    f = sigmoid(z)
    p = np.where(f >= 0.5, 1, 0)
    return p


p = predict(X_train, w, b)
print(f"Part 1 Train Accuracy: {np.mean(p == y_train) * 100:.2f}%\n")


# =========================================================
# PART 2: REGULARIZED LOGISTIC REGRESSION (Microchip QA)
# =========================================================
X_train, y_train = load_data("data/ex2data2.txt")

plot_data(X_train, y_train, pos_label="Accepted", neg_label="Rejected")
plt.ylabel("Microchip Test 2")
plt.xlabel("Microchip Test 1")
plt.legend(loc="upper right")
plt.show()

X_mapped = map_feature(X_train[:, 0], X_train[:, 1])
print("Shape after feature mapping:", X_mapped.shape)


# Exercise 5: Regularized cost function
def compute_cost_reg(X, y, w, b, lambda_=1):
    m, n = X.shape
    cost_without_reg = compute_cost(X, y, w, b)
    reg_cost = lambda_ * (1 / (2 * m)) * np.sum(np.square(w))
    return cost_without_reg + reg_cost


# Exercise 6: Regularized gradient
def compute_gradient_reg(X, y, w, b, lambda_=1):
    m, n = X.shape
    dj_db, dj_dw = compute_gradient(X, y, w, b)
    for i in range(w.shape[0]):
        dj_dw[i] += (lambda_ / m) * w[i]
    return dj_db, dj_dw


np.random.seed(1)
initial_w = np.random.rand(X_mapped.shape[1])
initial_b = 0.5
print(
    "Regularized cost:",
    compute_cost_reg(X_mapped, y_train, initial_w, initial_b, 0.5),
)

np.random.seed(1)
initial_w = np.random.rand(X_mapped.shape[1]) - 0.5
initial_b = 1.0
w, b, J_history, _ = gradient_descent(
    X_mapped,
    y_train,
    initial_w,
    initial_b,
    compute_cost_reg,
    compute_gradient_reg,
    alpha=0.01,
    num_iters=10000,
    lambda_=0.01,
)

plot_decision_boundary(w, b, X_mapped, y_train)
plt.ylabel("Microchip Test 2")
plt.xlabel("Microchip Test 1")
plt.legend(loc="upper right")
plt.show()

p = predict(X_mapped, w, b)
print(f"Part 2 Train Accuracy: {np.mean(p == y_train) * 100:.2f}%")