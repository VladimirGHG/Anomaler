# Prerequisites

To build and run Anomaler, ensure the following dependencies are installed:

## System and Build Tools

- C++17/20 Compiler: Modern Clang or GCC.
- CMake (>=3.15) and Make, for build orchestration.

## C++ Dependencies (vcpkg)

- ZeroMQ (cppzmq): For high-throughput, asynchronous data transmission.
- CLI11: For robust command-line parsing.
- nlohmann_json: For JSON serialization between C++ and Python.

## Clone the Repo

```bash
git clone https://github.com/VladimirGHG/Anomaler.git
```

## Python

- Download the required libraries mentioned in requirements.txt, using:

```bash
pip install -r requirements.txt
```
