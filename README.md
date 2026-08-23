# Inception: Real-Time Smart Warehouse Safety & Anomaly Detection Pipeline

An end-to-end generative AI monitoring and safety auditing system built using the **Reactor SDK (`reactor/helios` world model)**, **FastAPI**, **OpenCV**, and Python. 

This project simulates an automated industrial warehouse environment in real-time, intercepts raw frame arrays in-memory, and executes concurrent computer vision checks to trigger safety and hazard alerts instantly.
* **🎬 Video Demonstration:** [Watch the Technical Demo](https://youtu.be/QI2QIqxWNDY)

---

## Architecture Overview

1. **World Model Generation (`reactor/helios`)**: Streams dynamic, prompt-driven smart warehouse simulations (featuring automated robotic arms, industrial shelving, and spatial telemetry overlays).
2. **Asynchronous Streaming (`FastAPI` & `uvicorn`)**: Delivers a lag-free, high-performance MJPEG video stream directly to a browser-based dashboard.
3. **In-Memory Safety Auditing (`OpenCV`)**: Intercepts raw `(768, 1280, 3)` RGB NumPy frame arrays on the fly, running lightweight color-masking and brightness thresholding to audit industrial safety zones.

---
### 💰 Resource Management & Financial Efficiency

| Category | Initial Allocation | Remaining Balance |
| :--- | :---: | :---: |
| **REACTOR** | 500,000 | 470,642 |

---

### 🤝 Acknowledgments & Tools

This project was developed through a structured technical pipeline with support from the following tools:
* Gemini: Utilized as an AI collaborator for architectural troubleshooting, debugging complex structural normalization logic, and optimizing code documentation. 
* REACTOR: Documentation on quickstart guide in Python
---

## Project Structure

```text
inception_smart_warehouse_safety/
├── stream_fastapi.py    # Main asynchronous FastAPI server & safety audit pipeline
├── .gitignore           # Excludes environment variables, virtual environments, and outputs
└── README.md            # Project documentation

