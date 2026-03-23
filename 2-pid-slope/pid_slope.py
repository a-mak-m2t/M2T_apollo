import matplotlib

matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import numpy as np
from control import tf, step_response
import math

"""## Vehicle System"""

# Define parameters for a simple second-order system (mass-spring-damper analogy)
mass = 1.0
damping_coefficient = 0.5
stiffness = 2.0

# Define the transfer function based on the parameters
# The transfer function for a mass-spring-damper system is typically 1 / (m*s^2 + c*s + k)
numerator = [1]
denominator = [mass, damping_coefficient, stiffness]
system_tf = tf(numerator, denominator)

# Display the transfer function
print("System Transfer Function:")
print(system_tf)

"""## PID Controller"""


def pid_controller(error, previous_error, integral_sum, Kp, Ki, Kd, dt):
    """
    Calculates the output of a PID controller.

    Args:
        error: The current error signal.
        previous_error: The error signal from the previous time step.
        integral_sum: The accumulated integral error.
        Kp: Proportional gain.
        Ki: Integral gain.
        Kd: Derivative gain.
        dt: Time step.

    Returns:
        The PID controller output and the updated integral sum.
    """
    # Proportional term
    proportional_term = Kp * error

    # Integral term
    integral_sum += error * dt
    integral_term = Ki * integral_sum

    # Derivative term
    derivative_term = Kd * (error - previous_error) / dt

    # PID output
    output = proportional_term + integral_term + derivative_term

    return output, integral_sum


"""## Adjustable Parameter

Student can adjust parameter can rerun all cells below.
"""

# Initialize PID parameters and variables
Kp = 10.0
Ki = 2.0
Kd = 1.0
dt = 0.01  # Time step
integral_sum = 0.0
previous_error = 0.0

"""## slope parameter
new parameter `slope_angle` to represent the angle of the slope in degrees.

"""

# Define parameters for the gravity
gravity = 9.81  # Acceleration due to gravity (m/s^2)

# 1. Define simulation parameters
total_simulation_time = 20.0
dt = 0.01  # Already defined, but reiterating for clarity
n_steps = int(total_simulation_time / dt)

# 2. Define the reference signal
reference = 1.0  # Step input

# 3. Initialize the system state [position, velocity]
initial_state = np.array([0.0, 0.0])  # Initial state for a second-order system

# Define the slope angles to compare, Adjustable by the student
slope_angles_to_compare = [10.0, 30.0]

# Initialize dictionaries to store results for each slope angle
results = {}

for slope_angle in slope_angles_to_compare:
    print(f"Simulating for slope angle: {slope_angle} degrees")

    # 4. Initialize variables for storing results for the current slope angle
    time_list = []
    pid_position_list = []
    pid_control_list = []
    pid_error_list = []

    # PID specific variables (already initialized, but good to keep track)
    # Kp, Ki, Kd, dt, integral_sum, previous_error

    # Initialize system states for PID for independent simulations
    pid_current_state = np.copy(initial_state)

    # Reset PID integral sum and previous error for the new simulation
    integral_sum = 0.0
    previous_error = 0.0

    # 5. Implement a simulation loop
    for i in range(n_steps):
        current_time = i * dt
        time_list.append(current_time)

        # 6. Calculate the error for controller
        pid_current_position = pid_current_state[0]

        pid_error = reference - pid_current_position

        pid_error_list.append(pid_error)

        # 7. For the PID controller:
        pid_control_signal, integral_sum = pid_controller(
            pid_error, previous_error, integral_sum, Kp, Ki, Kd, dt
        )
        previous_error = pid_error  # Update previous error for the next iteration
        pid_control_list.append(pid_control_signal)
        pid_position_list.append(pid_current_position)

        # 9. Simulate the system's response
        # PID system update: x1' = x2, x2' = (u - c*x2 - k*x1) / m
        pid_x1, pid_x2 = pid_current_state[0], pid_current_state[1]
        pid_x1_dot = pid_x2
        pid_x2_dot = (
            pid_control_signal
            - damping_coefficient * pid_x2
            - stiffness * pid_x1
            - mass * gravity * math.sin(math.radians(slope_angle))
        ) / mass

        pid_current_state[0] += pid_x1_dot * dt
        pid_current_state[1] += pid_x2_dot * dt

    # Store the results for the current slope angle
    results[slope_angle] = {
        "time": time_list,
        "position": pid_position_list,
        "control_signal": pid_control_list,
        "error": pid_error_list,
    }

"""## Visualize results

Plot the position, control signal, and error for the system on the slope.

"""

# Create a figure and a set of subplots
fig, axes = plt.subplots(3, 1, figsize=(10, 12), sharex=True)

# Plot Position for each slope angle
for slope_angle, data in results.items():
    axes[0].plot(
        data["time"], data["position"], label=f"PID Position ({slope_angle}° slope)"
    )
axes[0].axhline(y=reference, color="r", linestyle="--", label="Reference")
axes[0].set_ylabel("Position")
axes[0].legend()
axes[0].grid(True)

# Plot Control Signal for each slope angle
for slope_angle, data in results.items():
    axes[1].plot(
        data["time"],
        data["control_signal"],
        label=f"PID Control Signal ({slope_angle}° slope)",
    )
axes[1].set_ylabel("Control Signal")
axes[1].legend()
axes[1].grid(True)

# Plot Error for each slope angle
for slope_angle, data in results.items():
    axes[2].plot(data["time"], data["error"], label=f"PID Error ({slope_angle}° slope)")
axes[2].set_ylabel("Error")
axes[2].set_xlabel("Time (s)")
axes[2].legend()
axes[2].grid(True)

# Add a title to the entire figure
fig.suptitle("PID Controller Performance with Different Slope Angles", fontsize=16)

# Use tight_layout to prevent labels from overlapping
plt.tight_layout(rect=[0, 0.03, 1, 0.95])  # Adjust rect to leave space for suptitle

# Display the plot
plt.savefig("p1.png")
plt.show()
print("Figure saved as p1.png")
