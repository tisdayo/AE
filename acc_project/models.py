from dataclasses import dataclass


@dataclass
class VehicleState:
    position: float
    speed: float
    acceleration: float = 0.0


@dataclass
class LeadVehicleScenario:
    """Piecewise lead vehicle speed profile."""

    initial_position: float = 40.0
    initial_speed: float = 18.0

    def speed_at(self, t: float) -> float:
        if t < 8.0:
            return 18.0
        if t < 16.0:
            return 12.0
        if t < 24.0:
            return 16.0
        return 20.0


@dataclass
class EgoVehicleModel:
    dt: float
    max_accel: float = 2.5
    max_decel: float = -4.0
    # This is a simple linear drag surrogate for learning purposes.
    drag_coeff: float = 0.03

    def step(self, state: VehicleState, commanded_accel: float) -> VehicleState:
        # Actuator/vehicle limits: the controller may ask for more than the car can produce.
        accel = max(
            self.max_decel, min(self.max_accel, commanded_accel)
        )
        # A more detailed longitudinal model often includes rolling resistance and v^2 aero drag.
        # Here we keep a linear term so the first project stays easy to read and tune.
        net_accel = (
            accel - self.drag_coeff * state.speed
        )
        next_speed = max(0.0, state.speed + net_accel * self.dt)
        next_position = state.position + next_speed * self.dt
        return VehicleState(
            position=next_position,
            speed=next_speed,
            acceleration=net_accel,
        )
