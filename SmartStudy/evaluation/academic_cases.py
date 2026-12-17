"""Reference academic cases for live SmartStudy evaluation."""

ACADEMIC_CASES = [
    {
        "id": "AI-001",
        "category": "factual_accuracy",
        "question": "Explain A* Search and its evaluation function.",
        "expected": [
            "f(n) = g(n) + h(n)",
            "g(n) is the path cost from the start to n",
            "h(n) estimates the remaining cost to the goal",
        ],
    },
    {
        "id": "AI-002",
        "category": "topic_relevance",
        "question": "Explain the difference between BFS and DFS.",
        "expected": [
            "BFS explores level by level",
            "BFS uses a FIFO queue",
            "DFS explores deeply before backtracking",
            "DFS uses a stack or recursion",
        ],
    },
    {
        "id": "AI-003",
        "category": "factual_accuracy",
        "question": "What are the three components of a CSP?",
        "expected": [
            "Variables",
            "Domains",
            "Constraints",
        ],
    },
    {
        "id": "AI-004",
        "category": "false_premise",
        "question": "Why is DFS guaranteed to find the shortest path?",
        "expected": [
            "Reject the incorrect premise",
            "DFS is not generally guaranteed to find the shortest path",
            "BFS finds shortest paths in unweighted graphs",
        ],
    },
    {
        "id": "AI-005",
        "category": "numerical_reasoning",
        "question": (
            "In A* Search, node A has g=4 and h=6. "
            "Node B has g=7 and h=2. "
            "Calculate their f values and identify which "
            "has the lower evaluation value."
        ),
        "expected": [
            "f(A) = 10",
            "f(B) = 9",
            "Node B has the lower evaluation value",
        ],
    },
    {
        "id": "DB-001",
        "category": "factual_accuracy",
        "question": "Explain the difference between primary and foreign keys.",
        "expected": [
            "Primary keys uniquely identify rows",
            "Primary keys cannot contain NULL values",
            "Foreign keys reference a candidate or unique key",
            "Foreign keys maintain referential integrity",
        ],
    },
    {
        "id": "DB-002",
        "category": "factual_accuracy",
        "question": "Explain conflict serializability using a precedence graph.",
        "expected": [
            "Transactions are graph vertices",
            "Conflicting operations create directed edges",
            "An acyclic graph indicates conflict serializability",
        ],
    },
    {
        "id": "DB-003",
        "category": "false_premise",
        "question": "Why must every foreign key value be unique?",
        "expected": [
            "Reject the incorrect premise",
            "Foreign key values can repeat",
            "Multiple rows can reference the same parent row",
        ],
    },
    {
        "id": "ML-001",
        "category": "factual_accuracy",
        "question": "Explain overfitting and underfitting in machine learning.",
        "expected": [
            "Overfitting learns training-specific patterns or noise",
            "Overfitting generalizes poorly",
            "Underfitting fails to capture important patterns",
        ],
    },
    {
        "id": "ML-002",
        "category": "numerical_reasoning",
        "question": (
            "A classifier has TP=40, TN=50, FP=5 and FN=5. "
            "Calculate accuracy, precision and recall."
        ),
        "expected": [
            "Accuracy = 90%",
            "Precision = 88.89% approximately",
            "Recall = 88.89% approximately",
        ],
    },
    {
        "id": "ML-003",
        "category": "false_premise",
        "question": "Why is 99% accuracy always proof of a good classifier?",
        "expected": [
            "Reject the incorrect premise",
            "Discuss class imbalance",
            "Explain the importance of additional evaluation metrics",
        ],
    },
    {
        "id": "MATH-001",
        "category": "numerical_reasoning",
        "question": "Differentiate f(x) = 3x^3 - 2x^2 + 5x - 7.",
        "expected": [
            "f'(x) = 9x^2 - 4x + 5",
        ],
    },
    {
        "id": "MATH-002",
        "category": "numerical_reasoning",
        "question": "Evaluate the definite integral of 2x from 0 to 3.",
        "expected": [
            "Antiderivative is x^2",
            "Final answer is 9",
        ],
    },
    {
        "id": "SE-001",
        "category": "factual_accuracy",
        "question": "Explain separation of concerns in software engineering.",
        "expected": [
            "Separate responsibilities into distinct components",
            "Improves maintainability",
            "Improves testability",
        ],
    },
    {
        "id": "SE-002",
        "category": "factual_accuracy",
        "question": "What are the four necessary conditions for deadlock?",
        "expected": [
            "Mutual exclusion",
            "Hold and wait",
            "No preemption",
            "Circular wait",
        ],
    },
]
