# State Machine Walker

Walks all available states within a state machine and renders the result.

![example output](doc/example_output.png)

## Installation

From the repository root run:

```
poetry install
```

dependencies will be installed automatically.

### External Requirements

`graphviz` is required for rendering the output and will need to be installed
prior to running.

## Usage

The application can be invoked from a `poetry shell` with:

```
sm_walker [options] output.png
```

or via

```
poetry run sm_walker output.png
```

The host name and address of the state machine server can be set
with the `--host` argument, or via the `SMW_HOST` environment variable,
with the former taking preference.

The host and port must be in the format `hostname:port` and supports
hostnames and IPv4 addresses, as well as IPv6 addresses within square
brackets. I.E: `[::1]:1234`

The transitions of the state machine are rendered to the provided
output as a PNG image.

### Demo Application

There is a stand alone demo application that does not need a remote
server to run. It is available by running:

```
sm_walker_demo output.png
```

## Development

Development dependencies can be installed with:

```
poetry install --with=dev
pre-commit install
```
