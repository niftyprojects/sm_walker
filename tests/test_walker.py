from pytest import fixture

from sm_walker.explorer import Node, StateExplorer
from sm_walker.walker import walk


@fixture
def current_node(mocker):
    return mocker.PropertyMock()


@fixture
def mock_explorer(mocker, current_node):
    exp = mocker.MagicMock(spec=StateExplorer)
    type(exp).start_node = mocker.PropertyMock(return_value=Node("START"))
    type(exp).final_node = mocker.PropertyMock(return_value=Node("END"))
    type(exp).current_node = current_node
    return exp


def test_walk_moves_to_node_with_unvisited_children_and_explores(
    mock_explorer, current_node
):
    node_a = Node("A")
    mock_explorer.find_unvisited_children.side_effect = [node_a, None]
    mock_explorer.explore_node.side_effect = [Node("C"), Node("B"), None]
    current_node.return_value = mock_explorer.start_node

    walk(mock_explorer)

    mock_explorer.traverse.assert_called_with(node_a)
    assert mock_explorer.explore_node.call_count == 3


def test_walk_finds_next_unexplored_node_and_repeats(mock_explorer):
    node_a = Node("A")
    node_f = Node("F")
    mock_explorer.find_unvisited_children.side_effect = [
        node_a,
        node_f,
        None,
        None,
    ]
    mock_explorer.explore_node.side_effect = [Node("C"), Node("B"), None, None]

    walk(mock_explorer)

    assert mock_explorer.find_unvisited_children.call_count == 4


def test_walk_traverses_to_final_when_not_ending_on_start_node(
    mocker, mock_explorer, current_node
):
    node_a = Node("A")
    mock_explorer.find_unvisited_children.side_effect = [node_a, None, None]
    mock_explorer.explore_node.side_effect = [Node("C"), Node("B"), None]
    current_node.return_value = Node("IN PROGRESS")

    walk(mock_explorer)

    mock_explorer.traverse.assert_has_calls(
        [mocker.call(node_a), mocker.call(mock_explorer.final_node)]
    )


def test_walk_repeats_until_no_unvisited_are_found_from_start_node(
    mocker, mock_explorer, current_node
):
    mock_explorer.find_unvisited_children.side_effect = [
        Node("A"),
        None,
        Node("B"),
        None,
    ]
    mock_explorer.explore_node.side_effect = [Node("C"), Node("B"), None, None]
    current_node.side_effect = [Node("IN PROGRESS"), mock_explorer.start_node]

    walk(mock_explorer)

    assert mock_explorer.find_unvisited_children.call_count == 4
