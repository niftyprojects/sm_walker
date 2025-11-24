from pytest import fixture, raises

from sm_walker.explorer import Node, StateExplorer
from sm_walker.state_machine import StateMachine, StateMachineError


@fixture
def mock_state(mocker):
    return mocker.PropertyMock()


@fixture
def mock_final_state(mocker):
    return mocker.PropertyMock()


@fixture
def mock_machine(mocker, mock_state, mock_final_state):
    machine = mocker.MagicMock(spec=StateMachine)
    type(machine).state = mock_state
    type(machine).final_state = mock_final_state
    machine.final_state.return_value = False
    return machine


@fixture
def mock_random(mocker):
    random = mocker.patch("random.choice")
    return random


@fixture
def explorer(mock_machine, mock_state, mock_final_state):
    mock_state.return_value = "A"
    mock_final_state.return_value = "FINAL"
    return StateExplorer(mock_machine)


def test_explore_moves_to_a_child(
    explorer, mock_machine, mock_random, mock_state
):
    mock_random.return_value = 2
    mock_machine.move.return_value = "G"
    mock_state.return_value = "A"

    explorer.explore_node()

    mock_random.assert_called_with([0, 1, 2])
    mock_machine.move.assert_called_with(2)


def test_explore_returns_valid_child(
    explorer, mock_machine, mock_random, mock_state
):
    mock_random.return_value = 2
    mock_machine.move.return_value = "G"
    mock_state.return_value = "A"

    new_node = explorer.explore_node()

    assert new_node.name == "G"


def test_explore_updates_node_with_child_information(
    explorer, mock_machine, mock_random, mock_state
):
    mock_random.return_value = 2
    mock_machine.move.return_value = "G"
    mock_state.return_value = "A"

    new_node = explorer.explore_node()

    assert explorer.nodes["A"].children[2] == new_node


def test_explore_only_considers_non_visited_children(
    explorer, mock_machine, mock_random, mock_state
):
    mock_random.return_value = 0
    mock_machine.move.return_value = "G"
    mock_state.return_value = "A"

    cur_node = explorer.nodes["A"]
    cur_node.children[0] = Node("B", (cur_node, 0))
    explorer.explore_node()

    mock_random.assert_called_with([1, 2])
    mock_machine.move.assert_called_with(0)


def test_explore_returns_existing_child(
    explorer, mock_machine, mock_random, mock_state
):
    mock_random.side_effect = [1, 0]
    mock_machine.move.side_effect = ["G", "G"]
    mock_state.side_effect = ["A", "B"]

    g_node = explorer.explore_node()

    node = Node("B")
    explorer.nodes[node.name] = node

    new_node = explorer.explore_node()

    assert new_node == g_node
    assert node.children[0] == new_node


def test_explore_returns_none_when_all_children_are_visited(
    explorer, mock_state
):
    mock_state.return_value = "A"
    cur_node = explorer.nodes["A"]
    cur_node.children[0] = Node("B", (cur_node, 0))
    cur_node.children[1] = Node("C", (cur_node, 1))
    cur_node.children[2] = Node("D", (cur_node, 2))

    assert explorer.explore_node() is None


def test_explore_doesnt_visit_children_of_final_node(explorer, mock_state):
    mock_state.return_value = "FINAL"

    assert explorer.explore_node() is None


def test_find_returns_node_with_unvisited_children(explorer):
    mock_state.return_value = "A"
    node = explorer.nodes["A"]
    node.children[0] = Node("B", (node, 0))
    node.children[1] = Node("C", (node, 1))
    node.children[2] = Node("D", (node, 2))

    assert explorer.find_unvisited_children().name == "B"


def test_find_checks_sub_nodes(explorer):
    mock_state.return_value = "A"
    node = explorer.nodes["A"]

    node_b = Node("B")
    node_b.children[0] = Node("E", (node_b, 0))
    node_b.children[1] = Node("F", (node_b, 1))
    node_b.children[2] = Node("G", (node_b, 2))
    node_c = Node("C")
    node_c.children[0] = Node("H", (node_c, 0))
    node_c.children[1] = Node("I", (node_c, 1))
    node_c.children[2] = Node("J", (node_c, 2))
    node_d = Node("D")
    node_d.children[0] = Node("K", (node_d, 0))
    node_d.children[1] = Node("L", (node_d, 1))
    node_d.children[2] = Node("M", (node_d, 2))

    node.children = [node_b, node_c, node_d]

    assert explorer.find_unvisited_children().name == "E"


def test_find_skips_nodes_already_processed(explorer):
    mock_state.return_value = "A"
    node = explorer.nodes["A"]
    node.children = [node, node, node]

    assert explorer.find_unvisited_children() is None


def test_find_skips_end_node(explorer):
    mock_state.return_value = "A"
    node = explorer.nodes["A"]

    node_b = explorer.final_node
    node_c = Node("C")
    node_c.children[0] = Node("H", (node_c, 0))
    node_c.children[1] = Node("I", (node_c, 1))
    node_c.children[2] = Node("J", (node_c, 2))
    node_d = Node("D")
    node_d.children[0] = Node("K", (node_d, 0))
    node_d.children[1] = Node("L", (node_d, 1))
    node_d.children[2] = Node("M", (node_d, 2))

    node.children = [node_b, node_c, node_d]

    assert explorer.find_unvisited_children().name == "H"


def test_find_updates_parents_as_nodes_are_walked(explorer):
    mock_state.return_value = "A"
    node = explorer.nodes["A"]

    node_b = explorer.final_node
    node_c = Node("C")
    node_c.children[0] = Node("H")
    node_c.children[1] = Node("I")
    node_c.children[2] = Node("J")
    node_d = Node("D")
    node_d.children[0] = Node("K")
    node_d.children[1] = Node("L")
    node_d.children[2] = Node("M")
    node.children = [node_b, node_c, node_d]

    explorer.find_unvisited_children()

    assert node_c.parent == (node, 1)
    assert node_d.children[2].parent == (node_d, 2)


def test_find_returns_current_node_when_unvisited_children(explorer):
    mock_state.return_value = "A"
    node = explorer.nodes["A"]
    node.children[0] = Node("B", (node, 0))
    node.children[1] = Node("C", (node, 1))

    assert explorer.find_unvisited_children().name == "A"


def test_traverse_steps_to_target_node(
    mocker, explorer, mock_machine, mock_state
):
    node_c = Node("C")
    node_d = Node("D", (node_c, 1))
    node_e = Node("E", (node_d, 0))
    node_d.children[0] = node_e
    node_c.children[1] = node_d

    # have to add the nodes into the explorer. Don't like it as it's
    # touching internal state.
    explorer.nodes["C"] = node_c
    explorer.nodes["D"] = node_d
    explorer.nodes["E"] = node_e

    mock_machine.move.side_effect = ["D", "E"]
    mock_state.return_value = "C"
    exp_calls = [mocker.call(1), mocker.call(0)]

    explorer.traverse(node_e)

    mock_machine.move.assert_has_calls(exp_calls)


def test_traverse_raises_error_if_nodes_dont_match(
    explorer, mock_machine, mock_state
):
    node_c = Node("C")
    node_d = Node("D", (node_c, 1))
    node_e = Node("E", (node_d, 0))
    node_d.children[0] = node_e
    node_c.children[1] = node_d

    # have to add the nodes into the explorer. Don't like it as it's
    # touching internal state.
    explorer.nodes["C"] = node_c
    explorer.nodes["D"] = node_d
    explorer.nodes["E"] = node_e

    mock_machine.move.side_effect = ["B"]
    mock_state.return_value = "C"

    with raises(StateMachineError, match="Unexpected state"):
        explorer.traverse(node_e)


def test_traverse_raises_error_if_node_is_unreachable(
    explorer, mock_machine, mock_state
):
    node_c = Node("C")
    node_d = Node("D")
    node_e = Node("E", (node_d, 0))
    node_d.children[0] = node_e
    node_c.children[1] = node_d

    explorer.nodes["C"] = node_c
    explorer.nodes["D"] = node_d
    explorer.nodes["E"] = node_e

    mock_state.return_value = "C"

    with raises(StateMachineError, match="Unreachable state"):
        explorer.traverse(node_e)
