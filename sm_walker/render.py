from pathlib import Path

import pydot

from sm_walker import StateExplorer


def render(explorer: StateExplorer, output: Path):
    graph = pydot.Dot("State Machine", graph_type="digraph")

    for node_name in explorer.nodes.keys():
        graph.add_node(pydot.Node(node_name))

    for node in explorer.nodes.values():
        if node != explorer.final_node:
            for idx in range(len(node.children)):
                child = node.children[idx]
                graph.add_edge(
                    pydot.Edge(node.name, child.name, label=f"{idx + 1}")
                )

    graph.write_png(output)
