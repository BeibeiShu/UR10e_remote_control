# UR10e Remote Control

Remote-control application for the Universal Robots UR10e robot.

The application uses:

- **RTDE** for communication with the UR10e robot
- **ZeroMQ (ZMQ)** for communication between system modules
- **Flask** for the web-based control interface
- **OPC UA** for external control and simulation integration

> **Important:** Remote Control must be enabled on the UR10e controller for this software to work.

> **Safety:** This application can command physical robot motion. Verify the robot's safety settings, joint limits, speed, acceleration, and workspace before operation. Always keep an emergency stop accessible.

---

## Requirements

- Python 3
- UR10e robot or URSim
- Static IP addresses for all participating devices
- Network access between all modules
- Remote Control enabled on the robot controller

Tested on:

- Linux Mint
- Ubuntu 22.04
- Windows 10
- Windows Subsystem for Linux (WSL)

---

## Installation

Create a Python virtual environment:

```bash
python3 -m venv .env
```

Activate it on Linux or WSL:

```bash
source .env/bin/activate
```

Activate it on Windows Command Prompt:

```bat
.env\Scripts\activate
```

Activate it on Windows PowerShell:

```powershell
.env\Scripts\Activate.ps1
```

When the environment is active, `(.env)` should appear in the terminal prompt. Packages will then be installed inside the virtual environment instead of globally.

Install the required dependencies:

```bash
python3 -m pip install --upgrade pip
pip install -r requirements.txt
```

On Windows, use `python` instead of `python3` if necessary.

---

## Project Structure

### `data/`

Contains latency measurements and summary reports from Joint 3 control experiments.

The experiments compare:

- Local and cloud-based communication
- A physical UR10e robot and URSim
- Command and response latency in different deployment environments

Files include:

- `joint3_cloud_latency_ur10e.csv` — Cloud latency measurements using the physical UR10e
- `joint3_cloud_latency_ursim.csv` — Cloud latency measurements using URSim
- `joint3_local_latency_ur10e.csv` — Local-network latency measurements using the physical UR10e
- `joint3_local_latency_ursim.csv` — Local-network latency measurements using URSim
- `joint3_cloud_summary.txt` — Summary of the cloud URSim test
- `joint3_cloud_summary_ur10e.txt` — Summary of the cloud UR10e test
- `joint3_local_summary.txt` — Summary of the local URSim test
- `joint3_local_summary_ur10e.txt` — Summary of the local UR10e test

The CSV files contain recorded latency measurements, while the TXT files contain summarized test results.

### `experiments/`

Contains scripts for measuring and analyzing the communication latency of the robot-control system.

- `full_loop_latency_test.py` — Runs a full-loop latency test for robot joint commands and records the results
- `analyze_latency_results.py` — Analyzes the recorded latency data and generates summary statistics

> **Warning:** The latency test may send motion commands to the robot. Verify the active control mode, joint limits, speed, acceleration, and workspace before running it on a physical UR10e.

### `static/`

Contains images and other static files used by the website.

### `templates/`

Contains the Flask HTML templates:

- `home.html` — Main page
- `JOINT_control.html` — Point-to-point control in joint space
- `TCP_control.html` — Linear control in TCP/end-effector space
- `videos/` — Containers for camera feeds

### `ur10e_bridge.py`

Connects directly to the UR10e using:

- RTDE Receive
- RTDE Control
- RTDE IO
- Dashboard Client

It receives the current robot state, sends motion and I/O commands, and communicates with the Middleware through ZMQ. Its update frequency is configured by `RTDE_FREQ` in `config.py`.

### `MWare.py`

Asynchronous Middleware that manages communication between:

- `ur10e_bridge.py`
- `Flask_server.py`
- `opcua_server.py`

It synchronizes robot data and manages control switching between Flask and OPC UA.

### `Flask_server.py`

Provides the web interface and handles user input.

It can:

- Display the current robot state
- Send target positions
- Control digital I/O in Flask control mode
- Display configured camera streams

Its update frequency is configured by `FLASK_FREQ`.

### `opcua_server.py`

Provides an OPC UA interface that mirrors the robot state and digital I/O.

When OPC UA control mode is active, connected OPC UA clients can send target positions. This interface can also be used with simulation software such as Visual Components.

Its update frequency is configured by `OPCUA_FREQ`.

### `ur10e_object.py`

Creates the UR10e object and nodes used by the OPC UA server, including:

- Joint positions
- TCP position and orientation
- Speed and acceleration
- Digital I/O
- Current and target values

### `config.py`

Contains the main application settings:

- IP addresses and ports
- Update frequencies
- Initial control mode
- Robot home position and joint limits
- Camera stream URLs
- Optional startup program

### `project_utils.py`

Contains shared utility and unit-conversion functions.

### `requirements.txt`

Contains the Python dependencies required by the project.

---

## Network Configuration

All participating hosts should use static IP addresses.

Setup instructions:

- [Windows static IP setup](https://kb.netgear.com/27476/How-do-I-set-a-static-IP-address-in-Windows)
- [Ubuntu/Linux static IP setup](https://www.freecodecamp.org/news/setting-a-static-ip-in-ubuntu-linux-ip-address-tutorial/)

Before starting the application, verify that:

- All configured IP addresses are correct and reachable
- The required ports are not used by other applications
- Firewall rules allow the configured connections
- The robot and the bridge host can communicate
- Remote Control is enabled on the robot controller

---

## Configuration

Edit `config.py` before starting the application.

### Operating Mode

Set the deployment environment:

- `ONLINE_MODE = True` — Flask is hosted on a cloud server
- `ONLINE_MODE = False` — Flask runs on the local network

### IP Addresses

Configure the following addresses:

- `IP_UR10e` — UR10e or URSim IP address
- `IP_BRIDGE` — Host running `ur10e_bridge.py`
- `IP_MWARE` — Host running `MWare.py`
- `IP_OPCUA` — Host running `opcua_server.py`
- `IP_FLASK_LOCAL` — Local Flask server address
- `IP_FLASK_CLOUD` — Public cloud Flask server address

### Ports

Configure and allow the required ports for:

- Flask
- OPC UA
- ZMQ communication
- Camera streams, if applicable

### Update Frequencies

Configure the update rates:

- `RTDE_FREQ`
- `FLASK_FREQ`
- `OPCUA_FREQ`

### Control Mode

Select the initial module allowed to send robot commands:

- `FLASK`
- `OPCUA`

### Robot Settings

Configure and verify:

- Home position
- Joint limits
- Movement speed
- Movement acceleration

### Network Cameras

Up to three RTSP camera links can be configured.

### Optional Startup Program

A startup program can optionally be loaded when the Flask server starts.

---

## Running the Application

Activate the virtual environment before starting the modules.

On Linux or WSL:

```bash
source .env/bin/activate
```

On Windows Command Prompt:

```bat
.env\Scripts\activate
```

On Windows PowerShell:

```powershell
.env\Scripts\Activate.ps1
```

It is recommended to start the modules in the following order, using separate terminals.

### 1. UR10e Bridge

```bash
python3 ur10e_bridge.py
```

### 2. Middleware

```bash
python3 MWare.py
```

### 3. Flask Server

```bash
python3 Flask_server.py
```

### 4. OPC UA Server

```bash
python3 opcua_server.py
```

The recommended startup order is:

```text
UR10e Bridge → Middleware → Flask Server → OPC UA Server
```

Other startup orders may also work because some modules can reconnect after the required services become available. However, the order above is recommended.

If a module does not connect correctly, restart the affected service after all modules have been started.

Check each terminal for IP, port, ZMQ, RTDE, or connection errors.

After the Flask server starts, open the following address in a browser:

```text
http://<flask-host-ip>:<flask-port>
```

> On Windows, use `python` instead of `python3` in the commands above if necessary.

---

## Control Modes

### Flask Mode

When Flask control mode is active:

- The web interface can send robot motion commands
- The web interface can control digital I/O
- OPC UA continues to display the robot state

### OPC UA Mode

When OPC UA control mode is active:

- OPC UA clients can send target positions
- Flask continues to display the current robot state
- External applications can control or simulate the robot

Always verify the active control mode before sending commands.

---

## Troubleshooting

If the system does not work correctly, check:

1. Remote Control is enabled on the robot.
2. The robot is powered on and not in an emergency or protective stop.
3. The IP addresses in `config.py` are correct.
4. All required ports are open and not already in use.
5. The selected control mode matches the command source.
6. All four modules are running.
7. The terminals do not show ZMQ, RTDE, Flask, or OPC UA errors.

If a module was started before its required connection was available, restart that module after all services are running.

---

## Security and Safety

This software is not a safety-rated control system.

Do not expose Flask, OPC UA, ZMQ, RTDE, or camera endpoints directly to the public internet without proper authentication, encryption, firewall rules, and network isolation.

The user is responsible for validating all robot commands and complying with applicable robot and workplace safety requirements.
