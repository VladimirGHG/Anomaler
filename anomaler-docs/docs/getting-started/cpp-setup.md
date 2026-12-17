# C++ Setup

The C++ dependencies are managed with the vcpkg checkout in `cpp_/vcpkg`.

## macOS

From the repository root, bootstrap vcpkg, install the dependencies, and build the C++ executable:

```bash
cd cpp_
./vcpkg/bootstrap-vcpkg.sh
./vcpkg/vcpkg install zeromq nlohmann-json cppzmq cserialport cli11 yaml-cpp
make
```

## Windows

From the repository root, bootstrap vcpkg, install the dependencies, and build the C++ executable:

```bat
cd cpp_
vcpkg\bootstrap-vcpkg.bat
vcpkg\vcpkg.exe install zeromq nlohmann-json cppzmq cserialport cli11 yaml-cpp
build.bat
```
