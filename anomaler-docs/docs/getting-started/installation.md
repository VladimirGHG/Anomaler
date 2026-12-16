# Setting Up C++

- Anomaler uses vcpkg to manage C++ dependencies. Install by running:

```bash
vcpkg\vcpkg install zeromq nlohmann-json cppzmq cserialport cli11 yaml-cpp
```

For MACOS and Windows, after installing the required libraries, the remaining setup part is a bit different. Please find the steps for both of those mentioned below.

## MACOS

- After installing all the needed packages, build the C++ Manager and run CMake while pointing to your vcpkg toolchain file:\

```bash
make
```

## Windows

- After installing all the needed packages, build the C++ Manager, and run the pre-written build.bat:\

```bash
cpp_\build.bat
```

## Generating the Flatbuffers' script for Python side

- Finally, based on the data structures defined in th .fbs file, the Python script for those should be generated. Locate the downloaded tools/flatbuffers/flatc compiler in the vcpkg/ and run the command:

```bash
./path/to/flatc \
  --python \
  --gen-object-api \
  -o ../py_analytics/serialization/generated/python \
  ../py_analytics/serialization/schemas/telemetry.fbs
```
