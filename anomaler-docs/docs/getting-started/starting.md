# Starting Anomaler

After having everything set up, you can easily run the clients on the C++ and Python sides using the below-mentioned commands.

## Run the C++ side

### To initialize a single stream: mentioning only the port, the frequency, the data source, the data transmission mechanism, and other features of the initialized data stream, is set to their default values. (Mention any port besides 5555, since it is used by default for the communication manager between C++ and Python)

```bash
cpp_/builds/main stream --port XXXX
```

### To run instances mentioned in the YAML config file

```bash
cpp_/builds/main group
```

## Run the Python side

There are no configuration specifications on Python's side. Everything needed is sent to Python from C++ by the manager when a data stream is initialized on the C++ side.

```bash
python -m py_analytics.main
```
