
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from simulator import t, signal, FS

# Smooth the sensor signal using a 5-sample moving average
smoothed = np.convolve(signal, np.ones(5) / 5, mode="same")

# Detect downward peaks (blinks)
# Ignore the first and last 0.1 seconds to avoid filter-edge effects
peaks, properties = find_peaks(
    -smoothed,
    prominence=30,
    distance=int(0.15 * FS)
)

peaks = peaks[(peaks > 0.1 * FS) & (peaks < (len(t) - 0.1 * FS))]

print("Detected individual blinks:", len(peaks))
print("Blink times:", np.round(t[peaks], 2))

# Visualize detected blinks
plt.figure(figsize=(12, 5))
plt.plot(t, signal, alpha=0.45, label="Raw signal")
plt.plot(t, smoothed, label="Smoothed signal")
plt.scatter(t[peaks], smoothed[peaks],
            color="red", s=65, label="Detected blinks")

plt.xlabel("Time (seconds)")
plt.ylabel("ADC reading")
plt.title("CareLink - Automatic Blink Detection")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
