# Anomaler

## Overview
Anomaler is a C++/Python system for streaming structured data to anomaly detection models and catching those anomalies. It supports both training and real-time evaluation, enabling efficient end-to-end anomaly detection across arbitrary data types. The system is designed to be modular, flexible, and compatible with ML pipelines.

## Prerequisites
To build and run Anomaler, ensure the following dependencies are installed:

### System and Build Tools:
* **C++17/20** Compiler: Modern Clang or GCC.
* **CMake** (>=3.15) and **Make**, for build orchestration.

### C++ Dependencies (vcpkg)
* **ZeroMQ** (cppzmq): For high-throughput, asynchronous data transmission.
* **CLI11**: For robust command line parsing.
* **nlohmann_json**: For JSON serialization between C++ and Python.

### Clone the Repo
    git clone https://github.com/VladimirGHG/Anomaler.git

### Python
* Download the required libraries mentioned in *requirements.txt*, using:
    `pip install -r requirements.txt`

## Setting Up C++
* Anomaler uses [vcpkg](https://github.com/microsoft/vcpkg) to manage C++ dependencies. Install by running:
    `vcpkg\vcpkg install zeromq nlohmann-json cppzmq cserialport cli11`
  
For MACOS and Windows, after installing the required libraries, the remaining setup part is a bit different. Please find the steps for both of those mentioned below.
### MACOS
* After installing all the needed packages, build the C++ Manager, and run CMake while pointing to your vcpkg toolchain file:\
  `cd cpp_`\
  `make`

### Windows
* After installing all the needed packages, build the C++ Manager, and run the pre-written build.bat:\
  `cd cpp_`\
  `.\build.bat`\
  
## Features
**End-to-end support**: Anomaler supports the end-to-end cycle of developing an anomaly detection model, from data generation and transformation to model training and evaluation.

**Hybrid ML support**: Native integration for online learning models (River's HalfSpaceTrees) and batch-based learning models (Sklearn's Isolated Forest).

**Distributed Architecture**: Decoupled C++ data ingestion and Python analytics via ZeroMQ for high concurrency and scalability.

**Full Control Through the CLI**: Easily control the entire process of setting up data streams, data sources, and machine models via CLI.

**Hardware Abstraction Layer**: You can connect nearly any sensor to the system using prebuilt abstract classes and add settings specifically to that sensor.

## Structure

Anomaler has a C++ data producer and a Python analytics service. They communicate over ZeroMQ, with JSON or FlatBuffers serialization.

The main Python components are:

* `py_analytics/main.py` starts the Python service.
* `py_analytics/manager/` manages stream and group runtimes.
* `py_analytics/workers/` receives stream data and runs the configured model strategy.
* `py_analytics/models/` contains the strategy interface, factory, and River and scikit-learn implementations.
* `py_analytics/config/` contains stream, group, and worker configuration types.
* `py_analytics/transport/` contains transport helpers. FlatBuffers schemas are in `py_analytics/serialization/schemas/`.
* `py_analytics/virtual_sensors/` contains sensor relationship analysis and virtual sensor logic.
* `py_analytics/models_saved/` is the default location for model snapshots.

The `cpp_/` directory contains the C++ producer. Public headers are in `cpp_/include/`, implementations are in `cpp_/src/`, and source adapters are in `cpp_/src/sources/`. The C++ CLI configures streams and their data sources.
    
## Starting Anomaler
After having everything set up, you can easily run the clients on the C++ and Python sides using the below-mentioned commands.

### Run the C++ side
#### A default run: by mentioning only the port, the frequency, the data source, the data transmission mechanism, and other features of the initialized data stream, is set to their default values. (Mention any port besides 5555, since it is used by default for communication manager between C++ and Python)
    cpp_/builds/main stream --port XXXX

### Run the Python side
#### There are no configuration specifications on Python's side. Everything needed is sent to Python from C++ by the manager when a data stream is initialized on the C++ side.
    python -m py_analytics.main

