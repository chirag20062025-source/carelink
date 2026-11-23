
import numpy as np
from scipy.signal import find_peaks
from simulator import t, signal, FS

# =====================================
# CARELINK - GESTURE CLASSIFIER
# =====================================

# Step 1: Smooth the sensor signal
# Edge padding avoids artificial dips at the boundaries
smoothed = np.convolve(
    np.pad(signal, (2, 2), mode="edge"),
    np.ones(5) / 5,
    mode="valid"
)

# Step 2: Detect individual eye blinks
peaks, properties = find_peaks(
    -smoothed,
    prominence=30,
    distance=int(0.15 * FS)
)

blink_times = t[peaks]

# Step 3: Group blinks occurring close together
groups = []

for blink_time in blink_times:
    if not groups:
        groups.append([blink_time])

    elif blink_time - groups[-1][-1] <= 0.7:
        groups[-1].append(blink_time)

    else:
        groups.append([blink_time])

# Step 4: Classify each blink group
print("\n================================")
print("   CARELINK GESTURE RECOGNITION")
print("================================")

print("Total blinks detected:", len(blink_times))

for group in groups:

    count = len(group)
    duration = group[-1] - group[0]

    if count >= 5 and duration >= 1.0:
        action = "SELECT"

    elif count == 2:
        action = "NEXT"

    else:
        action = "IGNORE"

    print(
        f"Time: {group[0]:.2f}s | "
        f"Blinks: {count} | "
        f"Action: {action}"
    )

print("\n================================")
print("Double Blink = NEXT")
print("Fast Blinking = SELECT")
print("================================")
