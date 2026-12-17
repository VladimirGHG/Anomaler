<div class="hero" markdown>

# Anomaler

Anomaler is a C++ and Python system for streaming structured data to anomaly detection models. It supports model training and real-time evaluation across configurable data streams.

[Getting Started :material-arrow-right:](getting-started/prerequisites.md){ .md-button .md-button--primary }
[View on GitHub :fontawesome-brands-github:](https://github.com/VladimirGHG/Anomaler){ .md-button }

</div>

---

## Features

<div class="grid cards" markdown>

-   :material-timer-sync-outline:{ .lg .middle } **End-to-end support**

    ---

    Anomaler supports the end-to-end cycle of developing an anomaly detection model, from data generation and transformation to model training and evaluation.

-   :material-graph-outline:{ .lg .middle } **Hybrid ML support**

    ---

    Native integration for online learning models (River's HalfSpaceTrees) and batch-based learning models (Sklearn's Isolated Forest).

-   :material-transit-connection-variant:{ .lg .middle } **Distributed Architecture**

    ---

    Decoupled C++ data ingestion and Python analytics via ZeroMQ for high concurrency and scalability.

-   :material-console:{ .lg .middle } **Full Control Through the CLI**

    ---

    Easily control the entire process of setting up data streams, data sources, and machine models via CLI.

-   :material-chip:{ .lg .middle } **Hardware Abstraction Layer**

    ---

    You can connect nearly any sensor to the system using prebuilt abstract classes and add settings specifically to that sensor.

</div>

## Prerequisites

To build and run Anomaler, ensure the following dependencies are installed:

### System and Build Tools
* **C++17** compiler.
* **Make** on macOS.
* **vcpkg** for C++ dependencies.

### C++ Dependencies (vcpkg)
* **ZeroMQ** (cppzmq): For high-throughput, asynchronous data transmission.
* **CLI11**: For robust command line parsing.
* **nlohmann_json**: For JSON serialization between C++ and Python.

### Clone the Repo
```bash
git clone https://github.com/VladimirGHG/Anomaler.git
```

### Python

Anomaler requires Python 3.12 and Poetry. Install the project dependencies from the repository root:
```bash
poetry env use 3.12
poetry install
```

[Full setup instructions :material-arrow-right:](getting-started/installation.md){ .md-button }

## Starting Anomaler

Start the Python service from the repository root:

```bash
poetry run python -m py_analytics.main
```

Start the C++ stream in a second terminal. On macOS or Linux:

```bash
cd cpp_
./builds/main stream --port 5554
```

On Windows, from `cpp_`:

```bat
builds\main.exe stream --port 5554
```

The Python manager uses port `5555` for discovery. Stream and group communication ports are configured on the C++ side.

## Structure

Anomaler consists of a Python analytics service and a C++ data producer. The `config/` directory contains group configuration files.

| Component | Description |
|---|---|
| `py_analytics/` | Manages streams, anomaly detection strategies, and virtual sensor analysis. |
| `cpp_/` | Generates, transforms, and sends data to the Python service. |
| `config/` | Defines stream groups and their settings. |

[Explore the full structure :material-arrow-right:](architecture/structure.md){ .md-button }
