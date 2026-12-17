# Structure

Anomaler contains a C++ data producer and a Python analytics service. The services exchange stream data over ZeroMQ using JSON or FlatBuffers serialization.

## Configuration

`config/group_config.yaml` defines stream groups, their sources, communication settings, and virtual sensor settings.

## Python package

The `py_analytics/` package contains the analytics service:

| Path | Responsibility |
|---|---|
| `main.py` | Starts the Python service. |
| `manager/` | Manages stream workers and group runtimes. |
| `workers/` | Receives stream data, applies the configured strategy, logs results, and saves model snapshots. |
| `models/` | Defines the strategy interface, strategy factory, and River and scikit-learn strategies. |
| `config/` | Defines stream, group, and worker configuration types. |
| `transport/` | Provides ZeroMQ discovery and FlatBuffers transport helpers. |
| `serialization/schemas/` | Contains the FlatBuffers schema. |
| `virtual_sensors/` | Contains virtual sensor and sensor relationship analysis. |
| `models_saved/` | Default location for saved model snapshots. |

## C++ application

The `cpp_/` directory contains the data producer and command-line interface:

| Path | Responsibility |
|---|---|
| `include/` | C++ headers. |
| `src/` | C++ application implementations and entry point. |
| `src/sources/` | Random, outlier, drift, and serial sensor sources. |
| `src/streaming/` | Stream and manager communication. |
| `src/cli/` | Stream command-line configuration. |
| `vcpkg/` | C++ dependency manager checkout. |
| `builds/` | Output location for the compiled application. |

## Data flow

The C++ application creates data points, groups them into batches, and sends them to the Python service. Python workers process each stream with its configured anomaly detection strategy. Group runtimes collect selected stream data for virtual sensor analysis.
