
import networkx as nx
import matplotlib.pyplot as plt


# ==========================================
# FUNCTION 1: GET POSITIVE INTEGER
# ==========================================

def get_positive_integer(message):

    while True:
        try:
            value = int(input(message))

            if value < 0:
                print("Enter a non-negative number!")
                continue

            return value

        except ValueError:
            print("Please enter a valid integer!")


# ==========================================
# FUNCTION 2: GET UNIQUE NAMES
# ==========================================

def get_names(count, category):

    names = []

    print(f"\nEnter {category} names:")

    for i in range(count):

        while True:

            name = input(
                f"Enter {category[:-1]} {i+1}: "
            ).strip()

            if not name:
                print("Name cannot be empty!")

            elif name in names:
                print("Duplicate name! Try again.")

            else:
                names.append(name)
                break

    return names


# ==========================================
# FUNCTION 3: DISPLAY MATRIX
# ==========================================

def display_matrix(title, processes, resources, matrix):

    print("\n" + title)
    print("-" * 55)

    print(f"{'Process':<12}", end="")

    for r in resources:
        print(f"{r:<10}", end="")

    print()

    for i, p in enumerate(processes):

        print(f"{p:<12}", end="")

        for value in matrix[i]:
            print(f"{value:<10}", end="")

        print()


# ==========================================
# MAIN PROGRAM
# ==========================================

print("\n========================================")
print("       DEADLOCK DETECTION SYSTEM")
print("        MULTIPLE RESOURCE INSTANCES")
print("========================================")


# STEP 1: GET PROCESS AND RESOURCE COUNTS

p_count = get_positive_integer(
    "\nEnter number of processes: "
)

r_count = get_positive_integer(
    "Enter number of resources: "
)

if p_count == 0 or r_count == 0:

    print("Processes and resources must be greater than zero.")

    raise SystemExit


# STEP 2: GET PROCESS AND RESOURCE NAMES

processes = get_names(p_count, "Processes")

resources = get_names(r_count, "Resources")


# STEP 3: GET TOTAL RESOURCE INSTANCES

print("\n========================================")
print("       TOTAL RESOURCE INSTANCES")
print("========================================")

total = []

for r in resources:

    count = get_positive_integer(
        f"Enter total instances of {r}: "
    )

    total.append(count)


# STEP 4: GET ALLOCATION MATRIX

print("\n========================================")
print("       RESOURCE ALLOCATION MATRIX")
print("========================================")

allocation = []

for i, p in enumerate(processes):

    print(f"\nEnter resources allocated to {p}:")

    row = []

    for j, r in enumerate(resources):

        value = get_positive_integer(
            f"Number of {r} allocated: "
        )

        row.append(value)

    allocation.append(row)


# STEP 5: VALIDATE ALLOCATIONS

for j, r in enumerate(resources):

    allocated = sum(
        allocation[i][j] for i in range(p_count)
    )

    if allocated > total[j]:

        print(
            f"\nERROR: Allocated instances of {r} "
            "exceed total instances."
        )

        raise SystemExit


# STEP 6: CALCULATE AVAILABLE RESOURCES

available = []

for j in range(r_count):

    allocated = sum(
        allocation[i][j] for i in range(p_count)
    )

    available.append(total[j] - allocated)


# STEP 7: GET REQUEST MATRIX

print("\n========================================")
print("       RESOURCE REQUEST MATRIX")
print("========================================")

request = []

for i, p in enumerate(processes):

    print(f"\nEnter current requests of {p}:")

    row = []

    for j, r in enumerate(resources):

        value = get_positive_integer(
            f"Number of {r} requested: "
        )

        row.append(value)

    request.append(row)


# STEP 8: DISPLAY MATRICES

display_matrix(
    "ALLOCATION MATRIX",
    processes,
    resources,
    allocation
)

display_matrix(
    "REQUEST MATRIX",
    processes,
    resources,
    request
)

print("\nAVAILABLE RESOURCES")

for j, r in enumerate(resources):

    print(f"{r}: {available[j]}")


# ==========================================
# STEP 9: DEADLOCK DETECTION ALGORITHM
# ==========================================

print("\n========================================")
print("       DEADLOCK DETECTION")
print("========================================")

work = available.copy()

finish = [
    all(allocation[i][j] == 0 for j in range(r_count))
    for i in range(p_count)
]

safe_sequence = [
    processes[i]
    for i in range(p_count)
    if finish[i]
]

while True:

    found = False

    for i in range(p_count):

        if finish[i]:
            continue

        can_finish = all(
            request[i][j] <= work[j]
            for j in range(r_count)
        )

        if can_finish:

            print(f"\n{processes[i]} can finish.")

            for j in range(r_count):

                work[j] += allocation[i][j]

            finish[i] = True

            safe_sequence.append(processes[i])

            print("Updated Work:", work)

            found = True

    if not found:
        break


# STEP 10: IDENTIFY DEADLOCKED PROCESSES

deadlocked = [
    processes[i]
    for i in range(p_count)
    if not finish[i]
    and any(allocation[i][j] > 0 for j in range(r_count))
]

print("\n========================================")
print("       FINAL RESULT")
print("========================================")

if deadlocked:

    print("\nDEADLOCK DETECTED!")

    print("\nDeadlocked processes:")

    for p in deadlocked:
        print(p)

else:

    print("\nNO DEADLOCK DETECTED!")

    print("\nAll processes can complete.")

print("\nProcesses that can finish:", safe_sequence)


# ==========================================
# STEP 11: GRAPH VISUALIZATION
# ==========================================

print("\nGenerating Resource Allocation Graph...")

G = nx.DiGraph()

# Add process nodes

for p in processes:

    G.add_node(p, type="process")


# Add resource nodes

for j, r in enumerate(resources):

    G.add_node(
        r,
        type="resource",
        total=total[j],
        available=available[j]
    )


# Create allocation and request edges

allocation_edges = []
request_edges = []

for i, p in enumerate(processes):

    for j, r in enumerate(resources):

        if allocation[i][j] > 0:

            allocation_edges.append(
                (r, p, allocation[i][j])
            )

        if request[i][j] > 0:

            request_edges.append(
                (p, r, request[i][j])
            )


# Add edges

for r, p, count in allocation_edges:

    G.add_edge(r, p, weight=count, edge_type="allocation")


for p, r, count in request_edges:

    G.add_edge(p, r, weight=count, edge_type="request")


# ==========================================
# STEP 12: CREATE CLEAN GRAPH LAYOUT
# ==========================================

plt.figure(figsize=(12, 8))

pos = {}

# Process nodes on left

for i, p in enumerate(processes):

    y = 3 - (i * 6 / max(len(processes) - 1, 1))

    pos[p] = (0, y)


# Resource nodes on right

for i, r in enumerate(resources):

    y = 3 - (i * 6 / max(len(resources) - 1, 1))

    pos[r] = (4, y)


# ==========================================
# STEP 13: NODE LABELS
# ==========================================

node_labels = {}

for p in processes:

    node_labels[p] = p


for j, r in enumerate(resources):

    node_labels[r] = (
        f"{r}\nTotal: {total[j]}\n"
        f"Available: {available[j]}"
    )


# Process node colors

process_colors = [
    "red" if p in deadlocked else "skyblue"
    for p in processes
]


# ==========================================
# STEP 14: DRAW PROCESS NODES
# ==========================================

nx.draw_networkx_nodes(
    G,
    pos,
    nodelist=processes,
    node_color=process_colors,
    node_shape="o",
    node_size=2200
)


# ==========================================
# STEP 15: DRAW RESOURCE NODES
# ==========================================

nx.draw_networkx_nodes(
    G,
    pos,
    nodelist=resources,
    node_color="lightgreen",
    node_shape="s",
    node_size=2600
)


# ==========================================
# STEP 16: DRAW NODE LABELS
# ==========================================

nx.draw_networkx_labels(
    G,
    pos,
    labels=node_labels,
    font_size=9,
    font_weight="bold"
)


# ==========================================
# STEP 17: DRAW ALLOCATION EDGES
# ==========================================

nx.draw_networkx_edges(
    G,
    pos,
    edgelist=[
        (r, p) for r, p, count in allocation_edges
    ],
    edge_color="blue",
    arrows=True,
    arrowsize=22,
    width=1.8,
    connectionstyle="arc3,rad=0.15",
    min_source_margin=18,
    min_target_margin=18
)


# ==========================================
# STEP 18: DRAW REQUEST EDGES
# ==========================================

nx.draw_networkx_edges(
    G,
    pos,
    edgelist=[
        (p, r) for p, r, count in request_edges
    ],
    edge_color="darkorange",
    arrows=True,
    arrowsize=22,
    width=1.8,
    connectionstyle="arc3,rad=-0.15",
    min_source_margin=18,
    min_target_margin=18
)


# ==========================================
# STEP 19: EDGE LABELS
# ==========================================

allocation_labels = {

    (r, p): str(count)

    for r, p, count in allocation_edges
}

request_labels = {

    (p, r): str(count)

    for p, r, count in request_edges
}


nx.draw_networkx_edge_labels(
    G,
    pos,
    edge_labels=allocation_labels,
    font_color="blue",
    font_size=10,
    label_pos=0.3
)


nx.draw_networkx_edge_labels(
    G,
    pos,
    edge_labels=request_labels,
    font_color="darkorange",
    font_size=10,
    label_pos=0.7
)


# ==========================================
# STEP 20: TITLE AND LEGEND
# ==========================================

if deadlocked:

    status = "DEADLOCK DETECTED"

else:

    status = "NO DEADLOCK DETECTED"


plt.title(
    "RESOURCE ALLOCATION GRAPH\n" + status,
    fontsize=15,
    fontweight="bold",
    pad=25
)


# Legend

plt.plot(
    [], [],
    color="blue",
    label="Allocation Edge"
)

plt.plot(
    [], [],
    color="darkorange",
    label="Request Edge"
)

plt.scatter(
    [], [],
    color="skyblue",
    label="Process"
)

plt.scatter(
    [], [],
    color="lightgreen",
    marker="s",
    label="Resource"
)

if deadlocked:

    plt.scatter(
        [], [],
        color="red",
        label="Deadlocked Process"
    )


plt.legend(
    loc="upper center",
    bbox_to_anchor=(0.5, -0.04),
    ncol=3
)


# ==========================================
# STEP 21: SAVE AND DISPLAY GRAPH
# ==========================================

plt.axis("off")

plt.xlim(-1.5, 5.5)
plt.ylim(-4.5, 4.5)

plt.tight_layout(pad=3)

plt.savefig(
    "resource_allocation_graph.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nGraph saved as resource_allocation_graph.png")

plt.show()


# ==========================================
# END OF PROGRAM
# ==========================================

print("\n========================================")
print("             PROGRAM END")
print("========================================")