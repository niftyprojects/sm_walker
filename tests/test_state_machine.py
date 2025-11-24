from pytest import fixture, raises

from sm_walker import state_machine


@fixture
def mock_socket(mocker):
    """Create a mocked socket for testing."""
    s = mocker.MagicMock()
    return s


@fixture(autouse=True)
def mock_connect(mocker, mock_socket):
    connect = mocker.patch("socket.create_connection")
    connect.return_value = mock_socket
    return connect


def test_state_machine_connects_to_host(mock_connect, mock_socket):
    mock_socket.recv.return_value = b"A\n"

    with state_machine.RemoteStateMachine("host", 1234):
        mock_connect.assert_called_with(("host", 1234))


def test_state_machine_gets_current_state(mock_connect, mock_socket):
    mock_socket.recv.return_value = b"A\n"

    with state_machine.RemoteStateMachine("host", 1234) as sm:
        mock_connect.assert_called_with(("host", 1234))
        mock_socket.recv.assert_called()
        assert sm.state == "A"


def test_state_machine_closes_socket_on_manager_exit(mock_socket):
    mock_socket.recv.return_value = b"A\n"

    with state_machine.RemoteStateMachine("host", 1234):
        pass

    mock_socket.close.assert_called()


def test_Z_is_a_final_state():
    sm = state_machine.RemoteStateMachine("", 0)
    assert sm.final_state == "Z"


def test_move_sends_command_to_server_and_updates_state(mock_socket):
    mock_socket.recv.return_value = b"G\n"
    with state_machine.RemoteStateMachine("", 0) as sm:
        assert sm.move(1) == "G"
        assert sm.state == "G"

    mock_socket.send.assert_called_with(b"2\n")


def test_move_raises_error_on_bad_response(mock_socket):
    mock_socket.recv.side_effect = [b"A\n", b"AA"]

    with state_machine.RemoteStateMachine("", 0) as sm:
        with raises(state_machine.StateMachineError, match="Invalid response"):
            sm.move(2)


def test_move_gets_next_state_after_moving_to_final_state(mock_socket):
    mock_socket.recv.side_effect = [b"A\n", b"Z\n", b"A\n"]

    with state_machine.RemoteStateMachine("", 0) as sm:
        ret_state = sm.move(2)
        assert ret_state == "Z"
        assert sm.state == "A"


def test_move_raises_error_on_bad_transition_vertecies(mock_socket):
    mock_socket.recv.return_value = b"A\n"

    with state_machine.RemoteStateMachine("", 0) as sm:
        with raises(
            state_machine.StateMachineError, match="Invalid transition vertex"
        ):
            sm.move(-1)
        with raises(
            state_machine.StateMachineError, match="Invalid transition vertex"
        ):
            sm.move(3)
