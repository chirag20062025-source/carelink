
import numpy as np
import matplotlib.pyplot as plt

# CareLink sampling frequency: 200 readings per second
FS = 200
DURATION = 12

# Time axis
t = np.arange(0, DURATION, 1 / FS)

# Simulated sensor baseline with small random noise
rng = np.random.default_rng(42)
signal = 180 + rng.normal(0, 2, len(t))


def add_blink(time, amplitude=85, width=0.06):
    """Simulate the sensor dip caused by eyelid movement."""
    global signal
    signal -= amplitude * np.exp(
        -0.5 * ((t - time) / width) ** 2
    )


# Natural blinks
add_blink(1.0)
add_blink(3.0)

# Double blink (SELECT)
add_blink(5.0)
add_blink(5.4)

# Fast blinking (HELP)
for blink_time in [8.0, 8.35, 8.7, 9.05, 9.4, 9.75]:
    add_blink(blink_time)

# Plot the simulated signal
plt.figure(figsize=(12, 5))
plt.plot(t, signal, label="IR sensor signal")

plt.axvspan(0.5, 3.5, alpha=0.1, color="green",
            label="Natural blinks")
plt.axvspan(4.7, 6.0, alpha=0.1, color="blue",
            label="Double blink: SELECT")
plt.axvspan(7.7, 10.2, alpha=0.1, color="red",
            label="Fast blinking: HELP")

plt.xlabel("Time (seconds)")
plt.ylabel("Simulated ADC reading")
plt.title("CareLink - Simulated Eye Blink Signals")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
