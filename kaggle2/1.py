import math
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


# =========================================================
# 1. LAB 11 FUNCTIONS (Exact implementations)
# =========================================================
def sigmoid(z):
    g = 1 / (1 + np.exp(-z))
    return g


def compute_cost(X, y, w, b, *argv):
    m, n = X.shape
    z = np.zeros(m)
    for i in range(m):
        z[i] = np.dot(w, X[i]) + b
    g = sigmoid(z)
    loss = (-y * np.log(g)) - ((1 - y) * (np.log(1 - g)))
    total_cost = np.sum(loss) / m
    return total_cost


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


def compute_cost_reg(X, y, w, b, lambda_=1):
    m, n = X.shape
    cost_without_reg = compute_cost(X, y, w, b)
    reg_cost = lambda_ * (1 / (2 * m)) * np.sum(np.square(w))
    return cost_without_reg + reg_cost


def compute_gradient_reg(X, y, w, b, lambda_=1):
    m, n = X.shape
    dj_db, dj_dw = compute_gradient(X, y, w, b)
    for i in range(w.shape[0]):
        dj_dw[i] += (lambda_ / m) * w[i]
    return dj_db, dj_dw


def gradient_descent(
    X, y, w_in, b_in, cost_function, gradient_function, alpha, num_iters, lambda_
):
    J_history = []
    for i in range(num_iters):
        dj_db, dj_dw = gradient_function(X, y, w_in, b_in, lambda_)
        w_in = w_in - alpha * dj_dw
        b_in = b_in - alpha * dj_db

        cost = cost_function(X, y, w_in, b_in, lambda_)
        J_history.append(cost)

        if i % math.ceil(num_iters / 5) == 0 or i == (num_iters - 1):
            print(f"  Iteration {i:4}: Cost {float(J_history[-1]):8.4f}")

    return w_in, b_in, J_history


def predict(X, w, b):
    m, n = X.shape
    z = np.zeros(m)
    for i in range(m):
        z[i] = np.dot(w, X[i]) + b
    f = sigmoid(z)
    return np.where(f >= 0.5, 1, 0)


# =========================================================
# 2. LOAD & VISUALIZE IRIS.csv
# =========================================================
df = pd.read_csv("IRIS.csv")
print("Dataset shape:", df.shape)
print(df.head(), "\n")

X = df[["sepal_length", "sepal_width", "petal_length", "petal_width"]].values
y_labels = df["species"].values
classes = df["species"].unique()

# Visualize Petal Length vs Petal Width across the 3 species
markers = ["k+", "yo", "bs"]
for idx, cls in enumerate(classes):
    subset = df[df["species"] == cls]
    plt.plot(
        subset["petal_length"],
        subset["petal_width"],
        markers[idx],
        label=cls,
    )
plt.xlabel("Petal Length (cm)")
plt.ylabel("Petal Width (cm)")
plt.title("Iris Dataset Distribution")
plt.legend(loc="upper left")
plt.show()


# =========================================================
# 3. TRAIN ONE-VS-REST REGULARIZED LOGISTIC REGRESSION
# =========================================================
alpha = 0.1
iterations = 3000
lambda_ = 0.01

all_w = []
all_b = []

for cls in classes:
    print(f"\nTraining binary classifier for: {cls} vs Rest")
    y_binary = (y_labels == cls).astype(float)

    initial_w = np.zeros(X.shape[1])
    initial_b = 0.0

    w, b, J_history = gradient_descent(
        X,
        y_binary,
        initial_w,
        initial_b,
        compute_cost_reg,
        compute_gradient_reg,
        alpha,
        iterations,
        lambda_,
    )
    all_w.append(w)
    all_b.append(b)

    bin_preds = predict(X, w, b)
    print(f"  Binary Accuracy ({cls}): {np.mean(bin_preds == y_binary) * 100:.2f}%")

# =========================================================
# 4. MULTICLASS PREDICTION & OVERALL ACCURACY
# =========================================================
all_w = np.array(all_w)  # shape: (3, 4)
all_b = np.array(all_b)  # shape: (3,)

# Compute probability for each of the 3 classes and pick the highest
probabilities = sigmoid(X @ all_w.T + all_b)
predicted_indices = np.argmax(probabilities, axis=1)
predicted_species = classes[predicted_indices]

overall_accuracy = np.mean(predicted_species == y_labels) * 100
print(f"\nOverall Multiclass Train Accuracy on IRIS.csv: {overall_accuracy:.2f}%")