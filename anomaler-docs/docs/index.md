<div class="hero" markdown>

# Anomaler

Anomaler is a C++/Python system for streaming structured data to anomaly detection models and catching those anomalies. It supports both training and real-time evaluation, enabling efficient end-to-end anomaly detection across arbitrary data types. The system is designed to be modular, flexible, and compatible with ML pipelines.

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
* **C++17/20** Compiler: Modern Clang or GCC.
* **CMake** (>=3.15) and **Make**, for build orchestration.

### C++ Dependencies (vcpkg)
* **ZeroMQ** (cppzmq): For high-throughput, asynchronous data transmission.
* **CLI11**: For robust command line parsing.
* **nlohmann_json**: For JSON serialization between C++ and Python.

### Clone the Repo
```bash
git clone https://github.com/VladimirGHG/Anomaler.git
```

### Python
Download the required libraries mentioned in *requirements.txt*, using:
```bash
pip install -r requirements.txt
```

[Full setup instructions :material-arrow-right:](getting-started/installation.md){ .md-button }

## Starting Anomaler

After having everything set up, you can easily run the clients on the C++ and Python sides using the below-mentioned commands.

### Run the C++ side
A default run: by mentioning only the port, the frequency, the data source, the data transmission mechanism, and other features of the initialized data stream, is set to their default values. (Mention any port besides 5555, since it is used by default for communication manager between C++ and Python)
```bash
cpp_/builds/main stream --port XXXX
```

### Run the Python side
There are no configuration specifications on Python's side. Everything needed is sent to Python from C++ by the manager when a data stream is initialized on the C++ side.
```bash
python -m py_analytics.main
```

## Structure

Anomaler consists of two main parts:

| Component | Description |
|---|---|
| `py_analytics/` | Where the ML models and everything connected with them are defined. |
| `cpp_/` | Responsible for data generation, data transformation, and data transfer to the Python side. |

[Explore the full structure :material-arrow-right:](architecture/structure.md){ .md-button }