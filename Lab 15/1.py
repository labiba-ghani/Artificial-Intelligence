
import numpy as np
import matplotlib.pyplot as plt


# ==========================================
# 1. DATASET
# ==========================================

X_train = np.array([
    [1, 1, 1],
    [1, 0, 1],
    [1, 0, 0],
    [1, 0, 0],
    [1, 1, 1],
    [0, 1, 1],
    [0, 0, 0],
    [1, 0, 1],
    [0, 1, 0],
    [1, 0, 0]
])

y_train = np.array([
    1, 1, 0, 0, 1, 0, 0, 1, 1, 0
])

feature_names = [
    "Brown Cap",
    "Tapering Stalk Shape",
    "Solitary"
]

print("First few elements of X_train:")
print(X_train[:5])

print("\nType of X_train:", type(X_train))

print("\nFirst few elements of y_train:")
print(y_train[:5])

print("\nType of y_train:", type(y_train))

print("\nShape of X_train:", X_train.shape)
print("Shape of y_train:", y_train.shape)
print("Number of training examples:", len(X_train))


# ==========================================
# 2. EXERCISE 1 - COMPUTE ENTROPY
# ==========================================

def compute_entropy(y):

    entropy = 0.0

    if len(y) == 0:
        return entropy

    n_examples = len(y)

    p = np.sum(y == 1) / n_examples

    if p not in [0.0, 1.0]:

        entropy = (
            -p * np.log2(p)
            - (1 - p) * np.log2(1 - p)
        )

    return entropy


print("\nEXERCISE 1 - ENTROPY")

print(
    "Entropy at root node:",
    compute_entropy(y_train)
)


# ==========================================
# 3. EXERCISE 2 - SPLIT DATASET
# ==========================================

def split_dataset(X, node_indices, feature):

    left_indices = []
    right_indices = []

    for index in node_indices:

        if X[index, feature] == 1:
            left_indices.append(index)

        else:
            right_indices.append(index)

    return left_indices, right_indices


root_indices = list(range(len(X_train)))

print("\nEXERCISE 2 - SPLIT DATASET")

# Case 1
feature = 0

left_indices, right_indices = split_dataset(
    X_train, root_indices, feature
)

print("\nCASE 1:")
print("Left indices:", left_indices)
print("Right indices:", right_indices)

# Case 2
root_indices_subset = [0, 2, 4, 6, 8]

left_indices, right_indices = split_dataset(
    X_train, root_indices_subset, feature
)

print("\nCASE 2:")
print("Left indices:", left_indices)
print("Right indices:", right_indices)


# ==========================================
# 4. EXERCISE 3 - INFORMATION GAIN
# ==========================================

def compute_information_gain(
    X, y, node_indices, feature
):

    if len(node_indices) == 0:
        return 0.0

    left_indices, right_indices = split_dataset(
        X, node_indices, feature
    )

    y_node = y[node_indices]
    y_left = y[left_indices]
    y_right = y[right_indices]

    w_left = len(left_indices) / len(node_indices)
    w_right = len(right_indices) / len(node_indices)

    entropy_node = compute_entropy(y_node)
    entropy_left = compute_entropy(y_left)
    entropy_right = compute_entropy(y_right)

    weighted_average_entropy = (
        w_left * entropy_left
        + w_right * entropy_right
    )

    information_gain = (
        entropy_node - weighted_average_entropy
    )

    return information_gain


print("\nEXERCISE 3 - INFORMATION GAIN")

for feature in range(X_train.shape[1]):

    gain = compute_information_gain(
        X_train,
        y_train,
        root_indices,
        feature
    )

    print(
        f"{feature_names[feature]}: {gain:.6f}"
    )


# ==========================================
# 5. EXERCISE 4 - GET BEST SPLIT
# ==========================================

def get_best_split(X, y, node_indices):

    num_features = X.shape[1]

    best_feature = -1
    max_information_gain = 0.0

    for feature_index in range(num_features):

        information_gain = compute_information_gain(
            X, y, node_indices, feature_index
        )

        if information_gain > max_information_gain:

            max_information_gain = information_gain
            best_feature = feature_index

    return best_feature


best_feature = get_best_split(
    X_train, y_train, root_indices
)

print("\nEXERCISE 4 - BEST SPLIT")
print("Best feature index:", best_feature)
print("Best feature name:", feature_names[best_feature])


# ==========================================
# 6. BUILD DECISION TREE RECURSIVELY
# ==========================================

tree = []


def build_tree_recursive(
    X, y, node_indices,
    branch_name, max_depth, current_depth
):

    best_feature = get_best_split(
        X, y, node_indices
    )

    # Stopping conditions
    if (
        current_depth == max_depth
        or best_feature == -1
    ):

        formatting = "-" * current_depth

        print(
            formatting,
            branch_name,
            "leaf node with indices",
            node_indices
        )

        prediction = int(
            np.sum(y[node_indices] == 1)
            >= np.sum(y[node_indices] == 0)
        )

        return {
            "prediction": prediction,
            "indices": node_indices
        }

    formatting = "-" * current_depth

    print(
        f"{formatting} Depth {current_depth}, "
        f"{branch_name}: Split on feature: "
        f"{best_feature} "
        f"({feature_names[best_feature]})"
    )

    left_indices, right_indices = split_dataset(
        X, node_indices, best_feature
    )

    tree.append(
        (left_indices, right_indices, best_feature)
    )

    left_child = build_tree_recursive(
        X, y, left_indices,
        "Left", max_depth, current_depth + 1
    )

    right_child = build_tree_recursive(
        X, y, right_indices,
        "Right", max_depth, current_depth + 1
    )

    return {
        "feature": best_feature,
        "left": left_child,
        "right": right_child
    }


print("\nBUILDING DECISION TREE")

decision_tree = build_tree_recursive(
    X_train,
    y_train,
    root_indices,
    "Root",
    max_depth=2,
    current_depth=0
)


# ==========================================
# 7. MAKE PREDICTIONS
# ==========================================

def predict(sample, node):

    if "prediction" in node:
        return node["prediction"]

    feature = node["feature"]

    if sample[feature] == 1:
        return predict(sample, node["left"])

    else:
        return predict(sample, node["right"])


predictions = np.array([
    predict(sample, decision_tree)
    for sample in X_train
])

accuracy = np.mean(predictions == y_train) * 100

print("\nPREDICTIONS")

print("Actual labels:   ", y_train)
print("Predicted labels:", predictions)
print(f"Training accuracy: {accuracy:.2f}%")


# ==========================================
# 8. VISUALIZE DECISION TREE
# ==========================================

def draw_tree(node, x, y, spacing):

    if "prediction" in node:

        label = (
            "Edible"
            if node["prediction"] == 1
            else "Poisonous"
        )

        color = "lightgreen" if node["prediction"] == 1 else "lightcoral"

        plt.text(
            x, y,
            label + "\n" + str(node["indices"]),
            ha="center",
            va="center",
            bbox=dict(
                boxstyle="round,pad=0.5",
                facecolor=color
            )
        )

        return

    feature = node["feature"]

    plt.text(
        x, y,
        feature_names[feature] + "?",
        ha="center",
        va="center",
        bbox=dict(
            boxstyle="round,pad=0.5",
            facecolor="lightblue"
        )
    )

    left_x = x - spacing
    right_x = x + spacing
    child_y = y - 1

    plt.plot(
        [x, left_x],
        [y, child_y],
        color="black"
    )

    plt.plot(
        [x, right_x],
        [y, child_y],
        color="black"
    )

    plt.text(
        (x + left_x) / 2,
        (y + child_y) / 2,
        "Yes (1)"
    )

    plt.text(
        (x + right_x) / 2,
        (y + child_y) / 2,
        "No (0)"
    )

    draw_tree(
        node["left"],
        left_x, child_y, spacing / 2
    )

    draw_tree(
        node["right"],
        right_x, child_y, spacing / 2
    )


plt.figure(figsize=(13, 7))

draw_tree(decision_tree, 0, 2, 4)

plt.title("Decision Tree - Mushroom Classification")
plt.xlim(-8, 8)
plt.ylim(-0.5, 2.5)
plt.axis("off")
plt.tight_layout()
plt.show()
