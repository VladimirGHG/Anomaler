# Features (Some are yet prospective)

End-to-end support: Anomaler supports the end-to-end cycle of developing an anomaly detection model, from data generation and transformation to model training and evaluation.

Hybrid ML support: Native integration for online learning models (River's HalfSpaceTrees) and batch-based learning models (Scikit-learn's Isolation Forest).

Distributed Architecture: Decoupled C++ data ingestion and Python analytics via ZeroMQ for high concurrency and scalability.

Full Control Through the CLI: Easily control the entire process of setting up data streams, data sources, and machine models via CLI.

Hardware Abstraction Layer: Easy sensor connection to the system using prebuilt abstract classes and add settings specifically to that sensor.

Virtual Sensor Creation Support (UNDER DEVELOPMENT): Sensor replication, allowing to reliably replace the broken physical sensors for a limited time, until those get replaced.
