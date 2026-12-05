import copy
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load Student_Marks.csv directly
df = pd.read_csv("Student_Marks.csv")
x_train = df["time_study"].to_numpy()
y_train = df["Marks"].to_numpy()

print("Shape of x_train:", x_train.shape)
print("Shape of y_train:", y_train.shape)

# 2. Compute Cost (Lab 10 - Exercise 1)
def compute_cost(x, y, w, b):
    m = x.shape[0]
    yp = np.dot(x, w) + b
    total_cost = (1 / (2 * m)) * np.sum((yp - y) ** 2)
    return total_cost

# 3. Compute Gradient (Lab 10 - Exercise 2)
def compute_gradient(x, y, w, b):
    m = x.shape[0]
    yp = np.dot(x, w) + b
    dj_db = (1 / m) * np.sum(yp - y)
    dj_dw = (1 / m) * np.sum((yp - y) * x)
    return dj_dw, dj_db

# 4. Batch Gradient Descent (Lab 10 - Section 2.6)
def gradient_descent(x, y, w_in, b_in, cost_function, gradient_function, alpha, num_iters):
    J_history = []
    w_history = []
    w = copy.deepcopy(w_in)
    b = b_in

    for i in range(num_iters):
        dj_dw, dj_db = gradient_function(x, y, w, b)
        w = w - alpha * dj_dw
        b = b - alpha * dj_db

        if i < 100000:
            cost = cost_function(x, y, w, b)
            J_history.append(cost)

        if i % math.ceil(num_iters / 10) == 0:
            w_history.append(w)
            print(f"Iteration {i:4d}: Cost {float(J_history[-1]):8.2f}")

    return w, b, J_history, w_history

# 5. Train the model
initial_w = 0.0
initial_b = 0.0
iterations = 1500
alpha = 0.01

w, b, J_history, _ = gradient_descent(
    x_train, y_train, initial_w, initial_b,
    compute_cost, compute_gradient, alpha, iterations
)

print(f"\nw, b found by gradient descent: {w:.6f}, {b:.6f}")

# 6. Plot the linear fit
predicted = w * x_train + b
plt.plot(x_train, predicted, c="b", label="Linear Fit")
plt.scatter(x_train, y_train, marker="x", c="r", label="Actual Data")
plt.title("Student Marks vs. Study Time")
plt.ylabel("Marks")
plt.xlabel("Study Time (hours)")
plt.legend()
plt.show()

# 7. Predict marks for new study hours
for hours in [3.5, 5.0, 7.0]:
    pred = hours * w + b
    print(f"For {hours} study hours, predicted marks: {pred:.2f}")