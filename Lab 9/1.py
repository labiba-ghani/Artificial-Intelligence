
import math


def minimax(node, depth, maximizing_player):
    # Base case: return the value of a leaf node
    if depth == 0 or isinstance(node, int):
        return node

    if maximizing_player:
        # MAX tries to find the highest possible value
        max_eval = -math.inf

        for child in node:
            evaluation = minimax(child, depth - 1, False)
            max_eval = max(max_eval, evaluation)

        return max_eval

    else:
        # MIN tries to find the lowest possible value
        min_eval = math.inf

        for child in node:
            evaluation = minimax(child, depth - 1, True)
            min_eval = min(min_eval, evaluation)

        return min_eval


# Game tree from Lab 9
game_tree = [
    [
        [-1, 4],
        [2, 6]
    ],
    [
        [-3, -5],
        [0, 7]
    ]
]

# Start Minimax from the root node (MAX)
result = minimax(game_tree, 3, True)

print("Optimal value:", result)
