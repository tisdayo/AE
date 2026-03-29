from dataclasses import dataclass, field


@dataclass
class PID:
    kp: float
    ki: float
    kd: float
    integral_min: float = -10.0
    integral_max: float = 10.0
    _integral: float = field(default=0.0, init=False)
    _previous_error: float = field(default=0.0, init=False)

    def update(self, error: float, dt: float) -> float:
        self._integral += error * dt
        # Clamp the integral term to reduce windup when the error persists.
        self._integral = max(
            self.integral_min, min(self.integral_max, self._integral)
        )
        derivative = (error - self._previous_error) / dt if dt > 0.0 else 0.0
        self._previous_error = error
        return self.kp * error + self.ki * self._integral + self.kd * derivative


@dataclass
class ACCController:
    cruise_speed: float = 22.0
    time_gap: float = 1.6
    min_distance: float = 8.0
    speed_pid: PID = field(default_factory=lambda: PID(kp=0.45, ki=0.08, kd=0.02))
    gap_pid: PID = field(default_factory=lambda: PID(kp=0.30, ki=0.04, kd=0.05))

    def desired_gap(self, ego_speed: float) -> float:
        return self.min_distance + self.time_gap * ego_speed

    def compute_accel(
        self,
        ego_speed: float,
        gap: float,
        lead_speed: float,
        dt: float,
    ) -> tuple[float, dict]:
        # Speed loop: track the desired cruise speed when the road ahead is free.
        speed_error = self.cruise_speed - ego_speed
        desired_gap = self.desired_gap(ego_speed)
        # Gap loop: positive gap_error means the actual distance is larger than required.
        gap_error = gap - desired_gap
        relative_speed = lead_speed - ego_speed

        cruise_accel = self.speed_pid.update(speed_error, dt)
        # Relative speed is blended into the spacing loop to make the response less myopic.
        gap_accel = self.gap_pid.update(gap_error + 0.6 * relative_speed, dt)

        if gap < desired_gap + 5.0:
            # Near the lead car, prioritize spacing so safety dominates comfort/speed tracking.
            commanded_accel = min(cruise_accel, gap_accel)
            mode = "gap-control"
        else:
            commanded_accel = cruise_accel
            # Far from the lead car, behave like a standard cruise controller.
            mode = "speed-control"

        telemetry = {
            "mode": mode,
            "speed_error": speed_error,
            "gap_error": gap_error,
            "desired_gap": desired_gap,
            "relative_speed": relative_speed,
            "cruise_accel": cruise_accel,
            "gap_accel": gap_accel,
        }
        return commanded_accel, telemetry
