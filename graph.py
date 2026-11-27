
import os
import math
import networkx as nx
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


def generate_graph(processes, resources, allocation,
                   request_matrix, total, available, deadlocked):

    # ==========================================
    # CREATE DIRECTED RESOURCE ALLOCATION GRAPH
    # ==========================================

    G = nx.DiGraph()

    G.add_nodes_from(processes, node_type="process")
    G.add_nodes_from(resources, node_type="resource")

    allocations = []
    requests = []

    normal_allocations = []
    normal_requests = []

    deadlock_allocations = []
    deadlock_requests = []

    allocation_labels = {}
    request_labels = {}

    deadlocked = set(deadlocked)

    # ==========================================
    # CREATE ALLOCATION AND REQUEST EDGES
    # ==========================================

    for i, process in enumerate(processes):

        for j, resource in enumerate(resources):

            allocated = allocation[i][j]
            requested = request_matrix[i][j]

            # Resource -> Process (Allocation)
            if allocated > 0:

                edge = (resource, process)

                allocations.append(edge)
                G.add_edge(*edge)

                allocation_labels[edge] = str(allocated)

                if process in deadlocked:
                    deadlock_allocations.append(edge)
                else:
                    normal_allocations.append(edge)

            # Process -> Resource (Request)
            if requested > 0:

                edge = (process, resource)

                requests.append(edge)
                G.add_edge(*edge)

                request_labels[edge] = str(requested)

                if process in deadlocked:
                    deadlock_requests.append(edge)
                else:
                    normal_requests.append(edge)

    # ==========================================
    # DYNAMIC GRAPH LAYOUT
    # ==========================================

    pos = {}

    process_radius = 4.5
    resource_radius = 8.5

    # Position processes around inner circle
    for i, process in enumerate(processes):

        angle = 2 * math.pi * i / len(processes)

        pos[process] = (
            process_radius * math.cos(angle),
            process_radius * math.sin(angle)
        )

    # Position resources around outer circle
    for i, resource in enumerate(resources):

        angle = (
            2 * math.pi * i / len(resources)
            + math.pi / max(1, len(resources))
        )

        pos[resource] = (
            resource_radius * math.cos(angle),
            resource_radius * math.sin(angle)
        )

    # ==========================================
    # FIGURE SIZE
    # ==========================================

    max_nodes = max(len(processes), len(resources))

    figure_size = max(12, min(20, max_nodes * 0.7))

    fig, ax = plt.subplots(
        figsize=(figure_size, figure_size * 0.85)
    )

    # ==========================================
    # PROCESS NODE COLORS
    # ==========================================

    process_colors = [
        "tomato" if p in deadlocked else "skyblue"
        for p in processes
    ]

    # ==========================================
    # DRAW PROCESS NODES
    # ==========================================

    nx.draw_networkx_nodes(
        G,
        pos,
        nodelist=processes,
        node_shape="o",
        node_color=process_colors,
        node_size=2200,
        edgecolors="black",
        linewidths=1.5,
        ax=ax
    )

    # ==========================================
    # DRAW RESOURCE NODES
    # ==========================================

    nx.draw_networkx_nodes(
        G,
        pos,
        nodelist=resources,
        node_shape="s",
        node_color="lightgreen",
        node_size=2800,
        edgecolors="black",
        linewidths=1.5,
        ax=ax
    )

    # ==========================================
    # NODE LABELS
    # ==========================================

    labels = {}

    for process in processes:
        labels[process] = process

    for j, resource in enumerate(resources):

        labels[resource] = (
            f"{resource}\n"
            f"Total: {total[j]}\n"
            f"Available: {available[j]}"
        )

    nx.draw_networkx_labels(
        G,
        pos,
        labels=labels,
        font_size=9,
        font_weight="bold",
        font_color="black",
        ax=ax
    )

    # ==========================================
    # NORMAL ALLOCATION EDGES (BLUE)
    # ==========================================

    if normal_allocations:

        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=normal_allocations,
            edge_color="blue",
            arrows=True,
            arrowstyle="-|>",
            arrowsize=24,
            width=2.2,
            connectionstyle="arc3,rad=0.12",
            min_source_margin=25,
            min_target_margin=25,
            ax=ax
        )

        nx.draw_networkx_edge_labels(
            G,
            pos,
            edge_labels={
                e: allocation_labels[e]
                for e in normal_allocations
            },
            font_color="blue",
            font_size=10,
            rotate=False,
            ax=ax
        )

    # ==========================================
    # NORMAL REQUEST EDGES (ORANGE)
    # ==========================================

    if normal_requests:

        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=normal_requests,
            edge_color="darkorange",
            arrows=True,
            arrowstyle="-|>",
            arrowsize=24,
            width=2.2,
            connectionstyle="arc3,rad=-0.12",
            min_source_margin=25,
            min_target_margin=25,
            ax=ax
        )

        nx.draw_networkx_edge_labels(
            G,
            pos,
            edge_labels={
                e: request_labels[e]
                for e in normal_requests
            },
            font_color="darkorange",
            font_size=10,
            rotate=False,
            ax=ax
        )

    # ==========================================
    # DEADLOCK ALLOCATION EDGES (RED)
    # ==========================================

    if deadlock_allocations:

        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=deadlock_allocations,
            edge_color="red",
            arrows=True,
            arrowstyle="-|>",
            arrowsize=28,
            width=3.5,
            connectionstyle="arc3,rad=0.12",
            min_source_margin=25,
            min_target_margin=25,
            ax=ax
        )

        nx.draw_networkx_edge_labels(
            G,
            pos,
            edge_labels={
                e: allocation_labels[e]
                for e in deadlock_allocations
            },
            font_color="red",
            font_size=11,
            font_weight="bold",
            rotate=False,
            ax=ax
        )

    # ==========================================
    # DEADLOCK REQUEST EDGES (RED DASHED)
    # ==========================================

    if deadlock_requests:

        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=deadlock_requests,
            edge_color="red",
            style="dashed",
            arrows=True,
            arrowstyle="-|>",
            arrowsize=28,
            width=3.5,
            connectionstyle="arc3,rad=-0.12",
            min_source_margin=25,
            min_target_margin=25,
            ax=ax
        )

        nx.draw_networkx_edge_labels(
            G,
            pos,
            edge_labels={
                e: request_labels[e]
                for e in deadlock_requests
            },
            font_color="red",
            font_size=11,
            font_weight="bold",
            rotate=False,
            ax=ax
        )

    # ==========================================
    # GRAPH TITLE
    # ==========================================

    status = (
        "DEADLOCK DETECTED"
        if deadlocked
        else "NO DEADLOCK DETECTED"
    )

    ax.set_title(
        f"RESOURCE ALLOCATION GRAPH\n{status}",
        fontsize=17,
        fontweight="bold",
        pad=30
    )

    # ==========================================
    # GRAPH LEGEND
    # ==========================================

    legend_items = [

        plt.Line2D(
            [0], [0],
            color="blue",
            lw=2.2,
            label="Allocation Edge"
        ),

        plt.Line2D(
            [0], [0],
            color="darkorange",
            lw=2.2,
            label="Request Edge"
        ),

        plt.Line2D(
            [0], [0],
            color="red",
            lw=3.5,
            label="Deadlock Allocation"
        ),

        plt.Line2D(
            [0], [0],
            color="red",
            lw=3.5,
            linestyle="dashed",
            label="Deadlock Request"
        ),

        plt.Line2D(
            [0], [0],
            marker="o",
            color="w",
            markerfacecolor="skyblue",
            markersize=10,
            label="Process"
        ),

        plt.Line2D(
            [0], [0],
            marker="s",
            color="w",
            markerfacecolor="lightgreen",
            markersize=10,
            label="Resource"
        ),

        plt.Line2D(
            [0], [0],
            marker="o",
            color="w",
            markerfacecolor="tomato",
            markersize=10,
            label="Deadlocked Process"
        )
    ]

    ax.legend(
        handles=legend_items,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.04),
        ncol=3,
        fontsize=9,
        frameon=True
    )

    # ==========================================
    # FINAL GRAPH SETTINGS
    # ==========================================

    ax.axis("off")

    ax.margins(0.25)

    fig.tight_layout()

    # ==========================================
    # SAVE GRAPH
    # ==========================================

    base_dir = os.path.dirname(
        os.path.abspath(__file__)
    )

    graph_dir = os.path.join(
        base_dir,
        "static",
        "graphs"
    )

    os.makedirs(
        graph_dir,
        exist_ok=True
    )

    graph_path = os.path.join(
        graph_dir,
        "resource_allocation_graph.png"
    )

    fig.savefig(
        graph_path,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print("Graph generated successfully!")

    return "graphs/resource_allocation_graph.png"
