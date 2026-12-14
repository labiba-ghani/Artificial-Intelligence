
# Lab 12 - Neural Networks for Handwritten Digit Recognition

import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense
import logging

logging.getLogger("tensorflow").setLevel(logging.ERROR)
tf.autograph.set_verbosity(0)

np.random.seed(42)
tf.random.set_seed(42)


# ==================================================
# 1. LOAD AND PREPARE DATASET
# ==================================================

(X_train, y_train), (_, _) = tf.keras.datasets.mnist.load_data()

# Select 500 images of digit 0 and 500 images of digit 1
zeros = X_train[y_train == 0][:500]
ones = X_train[y_train == 1][:500]

X = np.concatenate((zeros, ones), axis=0)

y = np.concatenate((
    np.zeros(500),
    np.ones(500)
)).astype(int).reshape(-1, 1)

# Resize images from 28x28 to 20x20
X = tf.image.resize(X[..., np.newaxis], (20, 20)).numpy()

# Normalize pixel values and flatten images
X = X.reshape(1000, 400) / 255.0

print("\n========== DATASET INFORMATION ==========")

print("First element of X:", X[0])
print("First element of y:", y[0, 0])
print("Last element of y:", y[-1, 0])

print("Shape of X:", X.shape)
print("Shape of y:", y.shape)


# ==================================================
# 2. VISUALIZE DATASET
# ==================================================

m, n = X.shape

fig, axes = plt.subplots(8, 8, figsize=(8, 8))
fig.tight_layout(pad=0.5)

for ax in axes.flat:

    random_index = np.random.randint(m)

    image = X[random_index].reshape(20, 20)

    ax.imshow(image, cmap="gray")
    ax.set_title(y[random_index, 0])
    ax.set_axis_off()

fig.suptitle("Handwritten Digits Dataset")
plt.tight_layout()
plt.show()


# ==================================================
# 3. EXERCISE 1 - TENSORFLOW MODEL
# ==================================================

model = Sequential(
    [
        tf.keras.Input(shape=(400,)),

        Dense(25, activation="sigmoid", name="layer1"),

        Dense(15, activation="sigmoid", name="layer2"),

        Dense(1, activation="sigmoid", name="layer3")
    ],
    name="my_model"
)

print("\n========== MODEL SUMMARY ==========")

model.summary()


# Calculate number of parameters
L1_num_params = 400 * 25 + 25
L2_num_params = 25 * 15 + 15
L3_num_params = 15 * 1 + 1

print("\nLayer 1 parameters:", L1_num_params)
print("Layer 2 parameters:", L2_num_params)
print("Layer 3 parameters:", L3_num_params)

print("Total parameters:",
      L1_num_params + L2_num_params + L3_num_params)


# Extract layers
layer1, layer2, layer3 = model.layers

W1, b1 = layer1.get_weights()
W2, b2 = layer2.get_weights()
W3, b3 = layer3.get_weights()

print("\n========== WEIGHT AND BIAS SHAPES ==========")

print(f"W1 shape = {W1.shape}, b1 shape = {b1.shape}")
print(f"W2 shape = {W2.shape}, b2 shape = {b2.shape}")
print(f"W3 shape = {W3.shape}, b3 shape = {b3.shape}")


# ==================================================
# 4. COMPILE AND TRAIN MODEL
# ==================================================

model.compile(
    loss=tf.keras.losses.BinaryCrossentropy(),
    optimizer=tf.keras.optimizers.Adam(0.001),
    metrics=["accuracy"]
)

print("\n========== MODEL TRAINING ==========")

history = model.fit(
    X,
    y,
    epochs=20,
    verbose=1
)


# ==================================================
# 5. TENSORFLOW PREDICTIONS
# ==================================================

print("\n========== TENSORFLOW PREDICTIONS ==========")

prediction_zero = model.predict(
    X[0].reshape(1, 400), verbose=0
)

prediction_one = model.predict(
    X[500].reshape(1, 400), verbose=0
)

print("Predicting a zero:", prediction_zero)
print("Predicting a one:", prediction_one)

yhat_zero = int(prediction_zero.item() >= 0.5)
yhat_one = int(prediction_one.item() >= 0.5)

print("Prediction after threshold:", yhat_zero)
print("Prediction after threshold:", yhat_one)

# Predict all images
tf_predictions = model.predict(X, verbose=0)

tf_yhat = (tf_predictions >= 0.5).astype(int)


# ==================================================
# 6. VISUALIZE TENSORFLOW PREDICTIONS
# ==================================================

fig, axes = plt.subplots(8, 8, figsize=(8, 8))

for ax in axes.flat:

    random_index = np.random.randint(m)

    image = X[random_index].reshape(20, 20)

    ax.imshow(image, cmap="gray")

    ax.set_title(
        f"{y[random_index, 0]}, {tf_yhat[random_index, 0]}"
    )

    ax.set_axis_off()

fig.suptitle("Actual Label, TensorFlow Prediction")
plt.tight_layout()
plt.show()


# ==================================================
# 7. EXERCISE 2 - NUMPY FORWARD PROPAGATION
# ==================================================

# Sigmoid activation function
def sigmoid(z):

    return 1 / (1 + np.exp(-z))


# Implement a dense layer manually
def my_dense(a_in, W, b, g):

    units = W.shape[1]

    a_out = np.zeros(units)

    for j in range(units):

        z = np.dot(W[:, j], a_in) + b[j]

        a_out[j] = g(z)

    return a_out


# Quick check
print("\n========== NUMPY DENSE LAYER TEST ==========")

x_tst = 0.1 * np.arange(1, 3).reshape(2,)

W_tst = 0.1 * np.arange(1, 7).reshape(2, 3)

b_tst = 0.1 * np.arange(1, 4).reshape(3,)

A_tst = my_dense(x_tst, W_tst, b_tst, sigmoid)

print("Test output:", A_tst)

expected = np.array([
    0.54735762,
    0.57932425,
    0.61063923
])

assert np.allclose(A_tst, expected)

print("Dense layer test passed!")


# Build a three-layer NumPy neural network
def my_sequential(x, W1, b1, W2, b2, W3, b3):

    a1 = my_dense(x, W1, b1, sigmoid)

    a2 = my_dense(a1, W2, b2, sigmoid)

    a3 = my_dense(a2, W3, b3, sigmoid)

    return a3


# Copy trained weights and biases from TensorFlow
W1, b1 = layer1.get_weights()
W2, b2 = layer2.get_weights()
W3, b3 = layer3.get_weights()


# Make NumPy predictions
print("\n========== NUMPY PREDICTIONS ==========")

for index in [0, 500]:

    prediction = my_sequential(
        X[index], W1, b1, W2, b2, W3, b3
    )

    yhat = int(prediction.item() >= 0.5)

    print("Predicted:", yhat, "Actual:", y[index, 0])


# ==================================================
# 8. COMPARE TENSORFLOW AND NUMPY
# ==================================================

fig, axes = plt.subplots(8, 8, figsize=(9, 9))

for ax in axes.flat:

    random_index = np.random.randint(m)

    image = X[random_index].reshape(20, 20)

    numpy_prediction = my_sequential(
        X[random_index], W1, b1, W2, b2, W3, b3
    )

    numpy_yhat = int(numpy_prediction.item() >= 0.5)

    ax.imshow(image, cmap="gray")

    ax.set_title(
        f"{y[random_index, 0]}, "
        f"{tf_yhat[random_index, 0]}, "
        f"{numpy_yhat}"
    )

    ax.set_axis_off()

fig.suptitle("Actual Label, TensorFlow, NumPy")
plt.tight_layout()
plt.show()


# ==================================================
# 9. EXERCISE 3 - VECTORIZED NUMPY
# ==================================================

def my_dense_v(A_in, W, b, g):

    Z = np.matmul(A_in, W) + b

    A_out = g(Z)

    return A_out


# Test vectorized dense layer
print("\n========== VECTORIZED DENSE LAYER TEST ==========")

X_tst = 0.1 * np.arange(1, 9).reshape(4, 2)

W_tst = 0.1 * np.arange(1, 7).reshape(2, 3)

b_tst = 0.1 * np.arange(1, 4).reshape(1, 3)

A_tst = my_dense_v(X_tst, W_tst, b_tst, sigmoid)

print(A_tst)

expected_v = np.array([
    [0.54735762, 0.57932425, 0.61063923],
    [0.57199613, 0.61301418, 0.65248946],
    [0.59628270, 0.64565631, 0.69210950],
    [0.62010643, 0.67699586, 0.72908792]
])

assert np.allclose(A_tst, expected_v)

print("Vectorized dense layer test passed!")


# Build vectorized neural network
def my_sequential_v(X, W1, b1, W2, b2, W3, b3):

    A1 = my_dense_v(X, W1, b1, sigmoid)

    A2 = my_dense_v(A1, W2, b2, sigmoid)

    A3 = my_dense_v(A2, W3, b3, sigmoid)

    return A3


# Predict all 1000 images simultaneously
Prediction = my_sequential_v(
    X, W1, b1, W2, b2, W3, b3
)

print("\n========== VECTORIZED PREDICTIONS ==========")

print("Prediction shape:", Prediction.shape)

Yhat = (Prediction >= 0.5).astype(int)

print("Predict a zero:", Yhat[0])
print("Predict a one:", Yhat[500])

# Verify TensorFlow and NumPy probabilities agree
assert np.allclose(Prediction, tf_predictions, atol=1e-5)

print("TensorFlow and NumPy comparison passed!")


# ==================================================
# 10. VISUALIZE VECTORIZED PREDICTIONS
# ==================================================

fig, axes = plt.subplots(8, 8, figsize=(8, 8))

for ax in axes.flat:

    random_index = np.random.randint(m)

    image = X[random_index].reshape(20, 20)

    ax.imshow(image, cmap="gray")

    ax.set_title(
        f"{y[random_index, 0]}, {Yhat[random_index, 0]}"
    )

    ax.set_axis_off()

fig.suptitle("Actual Label, Vectorized NumPy Prediction")
plt.tight_layout()
plt.show()


# ==================================================
# 11. MODEL ACCURACY
# ==================================================

accuracy = np.mean(y == Yhat) * 100

print("\n========== MODEL RESULTS ==========")

print(f"Training Accuracy: {accuracy:.2f}%")

print("Correct predictions:", np.sum(y == Yhat))

print("Incorrect predictions:", np.sum(y != Yhat))


# ==================================================
# 12. DISPLAY A MISCLASSIFIED IMAGE
# ==================================================

errors = np.where(y != Yhat)[0]

if len(errors) > 0:

    random_index = errors[0]

    plt.figure(figsize=(3, 3))

    plt.imshow(
        X[random_index].reshape(20, 20),
        cmap="gray"
    )

    plt.title(
        f"Actual: {y[random_index, 0]}, "
        f"Predicted: {Yhat[random_index, 0]}"
    )

    plt.axis("off")
    plt.show()

else:

    print("No misclassified images found.")


# ==================================================
# 13. TRAINING LOSS AND ACCURACY GRAPHS
# ==================================================

plt.figure(figsize=(7, 4))

plt.plot(history.history["loss"], marker="o")

plt.title("Training Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.grid(True)
plt.show()


plt.figure(figsize=(7, 4))

plt.plot(history.history["accuracy"], marker="o")

plt.title("Training Accuracy")
plt.xlabel("Epoch")
plt.ylabel("Accuracy")
plt.grid(True)
plt.show()

print("\nLab 12 completed successfully!")
