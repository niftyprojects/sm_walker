import logging
import random
from collections.abc import Iterable, MutableMapping, MutableSet
from dataclasses import dataclass, field
from typing import List, Self, Tuple

from .state_machine import StateMachine, StateMachineError

logger = logging.getLogger(__name__)


@dataclass
class Node:
    name: str
    parent: Tuple[Self, int] | None = None
    children: List[Self | None] = field(default_factory=list)

    def __post_init__(self):
        self.children = [None, None, None]


class StateExplorer:
    """Explores the available states in a StateMachine."""

    def __init__(self, sm: StateMachine):
        """Instance the class.

        Assumes that the state machine is in it's initial state at
        the start node.

        Parameters:
            sm (StateMachine): Instance of a State Machine to explore.
        """
        self.state_machine: StateMachine = sm
        self.nodes: MutableMapping[str, Node] = {}
        self._start_node = Node(self.state_machine.state)
        self._final_node = Node(self.state_machine.final_state)
        self.nodes[self._start_node.name] = self._start_node
        self.nodes[self._final_node.name] = self._final_node

    @property
    def start_node(self):
        return self._start_node

    @property
    def final_node(self):
        return self._final_node

    @property
    def current_node(self):
        return self.nodes[self.state_machine.state]

    def explore_node(self) -> Node | None:
        """Picks a non-visited child and moves to it.

        Returns:
            Node: The discovered child node.
            None: All children in this node have been found.
        """
        node = self.nodes[self.state_machine.state]

        unknown_children = [
            idx for idx in range(len(node.children)) if not node.children[idx]
        ]
        if len(unknown_children) > 0 and node != self.final_node:
            child_idx = random.choice(unknown_children)
            child_name = self.state_machine.move(child_idx)

            if child_name in self.nodes:
                child_node = self.nodes[child_name]
            else:
                child_node = Node(child_name, parent=(node, child_idx))
                self.nodes[child_name] = child_node
            node.children[child_idx] = child_node

            logger.debug(
                f"Found transition: {node.name}[{child_idx + 1}] -> {child_node.name}"
            )
            return child_node

    def find_unvisited_children(self) -> Node | None:
        """Finds a node with unvisited children from the current node.

        Returns:
            Node: The first node found that has unvisited children.
            None: All nodes have been visited.
        """
        node = self.nodes[self.state_machine.state]
        if None in node.children:
            return node
        visited = set()
        self._update_parent_info(node, visited)
        node.parent = None
        logger.info(f"Searching from '{node.name}' for unvisited states")
        return self._walk_children(node.children, visited=visited)

    def _walk_children(
        self, nodes: Iterable[Node], visited: MutableSet[str]
    ) -> Node | None:
        """Walks a list of nodes looking for unvisited children.

        Parameters:
            nodes (Iterable[Node]):
                A list of nodes to check for unvisited children.
            visited: (MutableSet[str]):
                A set of node names already visited.
        Returns:
            Node: The first node found that has unvisited children.
            None: All nodes have been visited.
        """
        child_nodes = []
        for node in nodes:
            if node != self.final_node and node.name not in visited:
                visited.add(node.name)
                self._update_parent_info(node, visited)

                if None in node.children:
                    return node
                else:
                    child_nodes += node.children
        # No empty nodes at this level, recurse.
        if len(child_nodes) > 0:
            return self._walk_children(child_nodes, visited)

    @staticmethod
    def _update_parent_info(node: Node, visited: MutableSet[str]) -> None:
        """Set the child node's parent to the current node.

        Only updates the child's parent if it hasn't already been
        visited.
        """
        for idx in range(len(node.children)):
            child = node.children[idx]
            if child and child.name not in visited:
                child.parent = (node, idx)

    def traverse(self, dst: Node) -> Node:
        """Traverses from the current node to the target node.

        Expects that the parents of the nodes are set up correctly. This
        would typically be called after a call to
        find_unvisited_children.

        Example:
            >>> ex = StateWalker()
            >>> # explore some nodes...
            >>> while ex.explore_node() is not None:
            >>>     continue
            >>> target_node = ex.find_unvisited_children()
            >>> cur_node = ex.traverse(target_node)

        Parameters:
            dst (Node): The destination node.
        Returns:
            Node: The target node.
        """

        def _calc_steps(src: Node, dst: Node):
            """Calculates the moves needed to get from src to dst."""
            steps = []
            cur_node = dst
            logger.debug(f"Planning move: '{src.name}' -> '{dst.name}'")
            while cur_node != src:
                if cur_node.parent is None:
                    raise StateMachineError(
                        f"Unreachable state '{dst.name}' from '{src.name}'"
                    )
                steps.append(cur_node.parent)
                cur_node, _ = cur_node.parent
            return steps[::-1]

        node_name = self.state_machine.state
        moves = _calc_steps(self.nodes[node_name], dst)

        for node, child_idx in moves:
            if node.name != node_name:
                raise StateMachineError(
                    f"Unexpected state '{node_name}', wanted '{node.name}'"
                )
            node_name = self.state_machine.move(child_idx)
            logger.debug(f"Moved {node.name}[{child_idx + 1}] -> {node_name}")
        return self.nodes[node_name]
