import logging

from .explorer import Node, StateExplorer

logger = logging.getLogger(__name__)


def walk(explorer: StateExplorer) -> None:
    """Walk the state tree and find every state.

    Upon return the explorer will be filled with all nodes
    and their children.

    Parameters:
        explorer (StateExplorer): Explorer to use.
    """
    node = explorer.find_unvisited_children()
    logger.info(f"Walking state chain from '{node.name}'")
    while node:
        node = _walk_chain(explorer, node)

        cur_node = explorer.current_node
        if cur_node != explorer.start_node:
            # The rest of this chain has been explored, but there
            # might be un-explored nodes furthur up.
            # Reset to start.
            logger.info(
                f"Reset '{cur_node.name}' to '{explorer.final_node.name}'"
            )
            explorer.traverse(explorer.final_node)
            node = explorer.find_unvisited_children()
    logger.info("Walk complete.")


def _walk_chain(explorer: StateExplorer, node: Node) -> Node | None:
    """Walk down a chain of nodes

    Parameters:
        explorer (StateExplorer): Explorer to use.
        node (Node): Current node to explore from.
    Returns:
        Node: Node where the chain stopped.
        None: Chain is finished.
    """
    while node:
        logger.info(f"Exploring from state '{node.name}'")
        explorer.traverse(node)

        while node:
            node = explorer.explore_node()
        node = explorer.find_unvisited_children()
    return node
