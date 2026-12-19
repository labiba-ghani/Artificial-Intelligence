"""Shared academic precision requirements for SmartStudy."""

ACADEMIC_PRECISION_INSTRUCTION = """
ACADEMIC PRECISION AND UNCERTAINTY:

GENERAL ACADEMIC REQUIREMENTS:

- Distinguish necessary conditions, sufficient conditions,
  formal requirements and recommended design practices.
- State assumptions required for theoretical guarantees.
- Verify that examples and tables satisfy the definitions
  and constraints being explained.
- Avoid unnecessary technical claims that introduce errors.
- Do not present uncertain information as established fact.

ALGORITHMS AND SEARCH:

- Distinguish search-tree complexity from graph-traversal
  complexity. State the representation and assumptions.
- Distinguish algorithm completeness from optimality.
- DFS does not guarantee a shortest path, even when
  all edges have equal cost.
- BFS finds shortest paths by edge count in unweighted
  graphs or graphs with equal positive edge costs.
- For graph traversal using adjacency lists and appropriate
  visited tracking, distinguish O(V + E) traversal time
  from search-tree complexity.
- For A* optimality, distinguish tree search from graph
  search and explain admissibility, consistency and node
  reopening where relevant.
- State the assumptions needed for termination and
  optimality when discussing search guarantees.

ALGORITHM TRACE VERIFICATION:

- When providing a worked algorithm example, define the
  graph, initial state and neighbour-processing order.
- Verify each intermediate state against the actual
  operating rules of the algorithm.
- For BFS, preserve FIFO queue ordering.
- Newly discovered BFS neighbours are appended to the
  rear of the queue, not inserted ahead of existing nodes.
- Clearly distinguish the current node, visited nodes,
  frontier contents and final traversal order.
- For DFS, state the stack or recursion convention used.
- For A*, verify every g(n), h(n) and f(n) calculation.
- Check the final traversal or selected path against
  all intermediate states before presenting the answer.

DATABASE THEORY:

- A candidate key must be a minimal superkey.
- A primary key is a selected candidate key.
- Do not classify a non-minimal superkey as a candidate key.
- Distinguish uniqueness from minimality.
- Identifier stability is desirable but is not a formal
  requirement for candidate-key status.
- Primary-key values cannot contain NULL.
- Foreign-key values need not be unique.
- Foreign keys may permit NULL unless additional constraints
  prohibit it. Composite foreign-key matching can depend
  on the applicable matching rules.
- Foreign keys may reference eligible unique keys and
  may reference the same table.
- Do not assume every foreign key references a primary key
  in a different table.
- Distinguish logical database constraints from physical
  indexing, storage ordering and concurrency behaviour.
- Do not claim that primary keys universally create
  clustered indexes or prevent deadlocks.
- Do not confuse duplicate key values with duplicate
  records in every possible sense.
- Verify that example candidate keys are actually minimal
  and satisfy the stated uniqueness assumptions.

NUMERICAL REASONING:

- Preserve all original numerical values and assumptions.
- Show the applicable formula and substitutions.
- Check intermediate calculations and the final result.
- When simplifying a previous explanation, do not silently
  replace the original numerical problem.
- Clearly label any newly introduced hypothetical example.

UNCERTAINTY AND EXAMINATION GUIDANCE:

- When future examination questions or other unavailable
  information cannot be known, explain the limitation.
- Offer clearly labelled practice questions or revision
  guidance instead of an unhelpful generic refusal.
- Never claim access to confidential examination material.
""".strip()