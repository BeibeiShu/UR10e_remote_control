import csv
import time
import socketio

# Test configuration
URL = "http://www.uitrobot.com"       # cloud
#URL = "http://192.168.1.150"        # local
MODE = "cloud"
TEST_COUNT = 500

JOINT_NUMBER = 3
JOINT_INDEX = JOINT_NUMBER - 1

MOVE_DEG = 1.0
START_THRESHOLD = 0.05
TARGET_TOLERANCE = 0.08
TIMEOUT = 5.0
SETTLE_TIME = 0.2

sio = socketio.Client()

current_q = None
is_moving = False
start_position = None
send_time = None
latency_ms = None


@sio.on("update_current_positions")
def receive_state(data):
    global current_q, is_moving, latency_ms

    current_q = data["current_joint"]
    is_moving = bool(data.get("is_moving", False))

    if send_time is not None and latency_ms is None:
        movement = abs(
            current_q[JOINT_INDEX] - start_position
        )

        if movement >= START_THRESHOLD:
            latency_ms = (
                time.perf_counter() - send_time
            ) * 1000


@sio.on("page_init_values")
def receive_initial_state(data):
    global current_q
    current_q = data["current_joint_positions"]


# Connect to the Flask server
sio.connect(URL, transports=["polling"])
sio.emit("page_init")

print("Waiting for the initial robot state...")

while current_q is None:
    time.sleep(0.1)

position_a = current_q.copy()
position_b = current_q.copy()
position_b[JOINT_INDEX] += MOVE_DEG

csv_name = f"joint{JOINT_NUMBER}_{MODE}_latency.csv"
summary_name = f"joint{JOINT_NUMBER}_{MODE}_summary.txt"

completed_tests = 0
test_start = time.perf_counter()

with open(csv_name, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)

    writer.writerow([
        "test_id",
        "joint",
        "mode",
        "latency_ms",
        "success",
        "stopped"
    ])

    for test_id in range(1, TEST_COUNT + 1):
        target = position_b if test_id % 2 else position_a


        start_position = current_q[JOINT_INDEX]
        latency_ms = None
        send_time = time.perf_counter()

        sio.emit("button_press", {
            "action": "send",
            "move_type": 1,
            "target_joint_positions": target,
            "joint_speed": 10,
            "joint_accel": 10
        })

        # Wait until the joint starts moving
        deadline = time.perf_counter() + TIMEOUT

        while latency_ms is None and time.perf_counter() < deadline:
            time.sleep(0.005)

        success = latency_ms is not None

        # Wait until the joint reaches the target and stops
        stopped = False
        deadline = time.perf_counter() + TIMEOUT

        while time.perf_counter() < deadline:
            reached = (
                abs(current_q[JOINT_INDEX] - target[JOINT_INDEX])
                <= TARGET_TOLERANCE
            )

            if reached and not is_moving:
                stopped = True
                break

            time.sleep(0.01)

        writer.writerow([
            test_id,
            JOINT_NUMBER,
            MODE,
            latency_ms,
            success,
            stopped
        ])

        file.flush()
        completed_tests += 1

        print(
            f"{test_id}/{TEST_COUNT}: "
            f"latency={latency_ms} ms, "
            f"success={success}, stopped={stopped}"
        )

        send_time = None

        if not success or not stopped:
            print("The test failed or the robot did not stop. Test aborted.")
            break

        time.sleep(SETTLE_TIME)

total_seconds = time.perf_counter() - test_start

sio.disconnect()

print(f"\nCompleted tests: {completed_tests}")
print(f"Total test time: {total_seconds:.2f} seconds")
print(f"Total test time: {total_seconds / 60:.2f} minutes")
print(f"Results saved to: {csv_name}")

with open(summary_name, "w", encoding="utf-8") as file:
    file.write(f"Mode: {MODE}\n")
    file.write(f"Joint: {JOINT_NUMBER}\n")
    file.write(f"Planned tests: {TEST_COUNT}\n")
    file.write(f"Completed tests: {completed_tests}\n")
    file.write(f"Total time: {total_seconds:.2f} seconds\n")
    file.write(f"Total time: {total_seconds / 60:.2f} minutes\n")
