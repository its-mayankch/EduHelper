"""Curated demonstration questions, not generated or simulated model output."""
TOPIC = "Data Structures and Algorithms"
# topic, difficulty, prompt, four choices, correct index, explanation
BANK = [
("Arrays","basic","What is the time complexity of accessing an array by index?",["O(1)","O(log n)","O(n)","O(n²)"],0,"An offset from the base address gives direct access."),
("Arrays","basic","Which structure stores elements in consecutive memory locations?",["Linked list","Array","Tree","Hash map"],1,"Arrays use contiguous element storage."),
("Linked lists","basic","What does a node in a singly linked list normally store?",["Only an index","Data and next pointer","Two child pointers","Only a hash"],1,"Each node links to its successor."),
("Stacks and queues","basic","Which order does a stack use?",["FIFO","LIFO","Sorted","Random"],1,"The last pushed item is popped first."),
("Stacks and queues","basic","Which structure is normally used for BFS?",["Stack","Queue","Heap","Set"],1,"A queue visits nodes in increasing unweighted distance."),
("Trees","basic","A binary tree node has at most how many children?",["1","2","3","Any number"],1,"A binary tree has left and right child positions."),
("Arrays","intermediate","Binary search on a sorted array takes how much time?",["O(n)","O(log n)","O(n log n)","O(1)"],1,"Each comparison halves the remaining search interval."),
("Arrays","intermediate","What pattern efficiently maintains the sum of a fixed-length contiguous window?",["Sliding window","DFS","Heap sort","Union-find"],0,"Add the incoming element and subtract the outgoing one."),
("Linked lists","intermediate","How can a cycle in a singly linked list be found with O(1) extra space?",["Sort nodes","Floyd's two pointers","BFS","Binary search"],1,"A fast pointer catches a slow one inside a cycle."),
("Stacks and queues","intermediate","Which structure helps match nested parentheses?",["Priority queue","Stack","Array of random indices","Disjoint set"],1,"The most recent unmatched opening bracket must close first."),
("Trees","intermediate","Inorder traversal of a valid binary search tree yields what?",["Level order","Descending order only","Nondecreasing keys","Random keys"],2,"Left subtree, node, then right subtree respects BST ordering."),
("Graphs","intermediate","Which algorithm finds shortest paths in an unweighted graph?",["DFS alone","BFS","Inorder traversal","Quick sort"],1,"BFS discovers nodes layer by layer."),
("Graphs","intermediate","Which representation is generally more space-efficient for sparse graphs?",["Adjacency matrix","Adjacency list","Dense 3D array","No representation"],1,"Adjacency lists require O(V+E) space."),
("Dynamic programming","intermediate","Memoization is best described as what?",["Bottom-up sorting","Caching recursive subproblem results","Random guessing","Deleting recursion"],1,"The cache avoids recomputing overlapping subproblems."),
("Trees","advanced","An AVL tree guarantees which worst-case search complexity?",["O(n²)","O(n)","O(log n)","O(1)"],2,"Height balance keeps the tree height logarithmic."),
("Graphs","advanced","Dijkstra's algorithm is generally valid under which constraint?",["All weights nonnegative","All weights negative","Graph is always a tree","Only directed cycles"],0,"The greedy finalized distance requires nonnegative weights."),
("Graphs","advanced","A directed graph admits a topological ordering exactly when it is what?",["Complete","Connected","Acyclic","Undirected"],2,"A directed cycle makes consistent dependency ordering impossible."),
("Graphs","advanced","What does union-find support efficiently with path compression and union by rank?",["Maintaining connected components","Finding medians","Deleting directed edges","Sorting strings"],0,"Find and union track disjoint component membership."),
("Dynamic programming","advanced","For 0/1 knapsack using 1D DP, iterate capacity in which direction per item?",["Increasing","Decreasing","Randomly","Only at full capacity"],1,"Decreasing iteration prevents reusing the same item."),
("Dynamic programming","advanced","Longest common subsequence uses DP over which state?",["Only length of one string","Pair of prefix lengths","Sorted characters","Only the last character"],1,"A state for two prefixes captures match/skip choices.")
]
ROADMAP = [
("Arrays","Indexing, sorting, two pointers and sliding window."),
("Linked lists","Node manipulation, fast/slow pointers and reversal."),
("Stacks and queues","LIFO/FIFO, monotonic stacks and BFS queues."),
("Trees","Traversals, binary search trees and balanced trees."),
("Graphs","Adjacency lists, BFS/DFS, weighted paths and topological sort."),
("Dynamic programming","Recursion, memoization, tabulation and state transitions.")
]
RESOURCES = [
{"title":"OpenDSA","url":"https://opendsa-server.cs.vt.edu/","description":"Interactive data structures and algorithms learning materials.","type":"Website"},
{"title":"VisuAlgo","url":"https://visualgo.net/en","description":"Algorithm visualizations and interactive examples.","type":"Tool"},
{"title":"MIT OpenCourseWare","url":"https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/","description":"University algorithms course and lecture materials.","type":"Course"},
{"title":"Take U Forward","url":"https://takeuforward.org/","description":"Structured DSA practice and explanations.","type":"Website"}
]

def is_demo(name):
    s=name.lower()
    return "dsa" in s.split() or "data structure" in s or s.strip() in {"algorithms","algorithm"}

def demo_questions(n,focus=None):
    rows=BANK
    if focus:
        filtered=[q for q in BANK if focus.lower() in q[0].lower() or q[0].lower() in focus.lower()]
        if filtered: rows=filtered
    if len(rows)>n and not focus:
        # Preserve difficulty coverage.
        groups=[[q for q in rows if q[1]==d] for d in ("basic","intermediate","advanced")]
        counts=[round(n*.3),round(n*.4)]
        rows=groups[0][:counts[0]]+groups[1][:counts[1]]+groups[2][:n-sum(counts)]
    return [{"topic":t,"difficulty":d,"question":q,"options":o,"answer":a,"explanation":e}
            for t,d,q,o,a,e in rows[:n]]
