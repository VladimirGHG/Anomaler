# Starting Anomaler

Start the Python service from the repository root:

```bash
poetry run python -m py_analytics.main
```

In a second terminal, start a C++ stream. On macOS or Linux:

```bash
cd cpp_
./builds/main stream --port 5554
```

To start streams from `config/group_config.yaml` instead, run:

```bash
./builds/main group
```

On Windows, from `cpp_`, run:

```bat
builds\main.exe stream --port 5554
```

To start configured streams on Windows:

```bat
builds\main.exe group
```

The Python manager uses port `5555` for discovery. Stream and group communication ports are set in the C++ stream options or group configuration.
