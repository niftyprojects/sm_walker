import re
import socket


class StateMachineError(RuntimeError):
    """Errors from operating the state machine."""

    pass


class StateMachine:
    """A state machine that can be operated on by a client.

    The state machine consists of a finite number of states, with all
    states having the same number of transitions. The final state
    automatically resets back to the initial state.
    """

    def move(self, vertex: int) -> str:
        """Transition to a new state.

        Parameters:
            vertex (int) : The transition vertex to take. Zero based.

        Raises:
            StateMachineError: Invalid transition vertex was supplied
            or another error occured.

        Returns:
            str: The new state.
        """
        raise NotImplementedError

    @property
    def state(self) -> str:
        """Get the current state.

        Returns:
            str: The current state.
        """
        raise NotImplementedError

    @property
    def final_state(self) -> str:
        """Get the final state"""
        raise NotImplementedError


class RemoteStateMachine(StateMachine):
    """Client talking to a remote state machine.

    Implements a context manager protocol to handle the remote
    connection. A socket.gaierror, socket.herror, or TimeoutError
    exception can be raised.

    Example:
        >>> with RemoteStateMachine("somehost.domain.com", 12345) as sm:
        >>>     cur_state = sm.state
        >>>     new_state = sm.move(1)
        >>>     print(f"{cur_state}(1) -> {new_state}")
    """

    # States from the server are a single character and a line-feed.
    RESP_MATCHER = re.compile(r"^([A-Z])$")

    def __init__(self, host: str, port: int):
        """Instance the class.

        Parameters:
            host (str): Host name or IP address to connect to.
            port (int): Port number to connect to.
        """
        self.host: str = host
        self.port: int = port
        self.sock = None
        self.cur_state: str | None = None

    def __enter__(self) -> StateMachine:
        self.sock = socket.create_connection((self.host, self.port))
        self.sock.settimeout(0.5)
        self.cur_state = self._process_response()
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.sock.close()

    def move(self, vertex: int):
        if vertex < 0 or vertex > 2:
            raise StateMachineError(f"Invalid transition vertex: {vertex}")

        data = "{}\n".format(vertex + 1).encode()
        self.sock.send(data)
        new_state = self._process_response()

        self.cur_state = (
            new_state
            if new_state != self.final_state
            else self._process_response()
        )

        return new_state

    @property
    def state(self) -> str:
        return self.cur_state

    @property
    def final_state(self) -> str:
        return "Z"

    def _process_response(self):
        """Processes the server response, decoding the new state."""
        data = self.sock.recv(2).decode("utf-8")
        m = self.RESP_MATCHER.match(data)
        if m:
            return m.group(1)
        else:
            raise StateMachineError(f"Invalid response from server: '{data}'")
