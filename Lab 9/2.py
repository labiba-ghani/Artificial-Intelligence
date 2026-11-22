
import math


def alpha_beta(node, depth, maximizing_player, alpha, beta):

    # Base case: return the leaf node value
    if depth == 0 or isinstance(node, int):
        return node

    if maximizing_player:
        # MAX tries to find the highest value
        max_eval = -math.inf

        for child in node:
            evaluation = alpha_beta(
                child, depth - 1, False, alpha, beta
            )

            max_eval = max(max_eval, evaluation)
            alpha = max(alpha, max_eval)

            # Stop exploring if pruning is possible
            if beta <= alpha:
                break

        return max_eval

    else:
        # MIN tries to find the lowest value
        min_eval = math.inf

        for child in node:
            evaluation = alpha_beta(
                child, depth - 1, True, alpha, beta
            )

            min_eval = min(min_eval, evaluation)
            beta = min(beta, min_eval)

            # Stop exploring if pruning is possible
            if beta <= alpha:
                break

        return min_eval


# Game tree from Lab 9
game_tree = [
    [
        [3, 5],
        [6, 9]
    ],
    [
        [1, 2],
        [0, -1]
    ]
]

# Start from the root node (MAX)
result = alpha_beta(
    game_tree, 3, True, -math.inf, math.inf
)

print("Optimal value:", result)
