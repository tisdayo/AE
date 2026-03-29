from dataclasses import dataclass
from pathlib import Path
import csv

from acc_project.controllers import ACCController
from acc_project.models import EgoVehicleModel, LeadVehicleScenario, VehicleState


@dataclass
class SimulationConfig:
    # dataclass is a lightweight way to bundle simulation parameters together.
    total_time: float = 30.0
    dt: float = 0.1
    initial_gap: float = 35.0
    ego_initial_speed: float = 20.0


def run_simulation(config: SimulationConfig) -> list[dict]:
    # list[dict] is a type hint: this function returns a list of telemetry records.
    scenario = LeadVehicleScenario(initial_position=config.initial_gap)
    ego_model = EgoVehicleModel(dt=config.dt)
    controller = ACCController()

    ego = VehicleState(position=0.0, speed=config.ego_initial_speed)
    lead = VehicleState(
        position=scenario.initial_position,
        speed=scenario.initial_speed,
    )

    history: list[dict] = []
    steps = int(config.total_time / config.dt)
    for step in range(steps + 1):
        t = step * config.dt
        lead.speed = scenario.speed_at(t)
        lead.position += lead.speed * config.dt

        gap = lead.position - ego.position
        command_accel, telemetry = (
            # The controller uses spacing and relative-speed errors to compute a desired accel.
            controller.compute_accel(
                ego_speed=ego.speed,
                gap=gap,
                lead_speed=lead.speed,
                dt=config.dt,
            )
        )

        ego = ego_model.step(ego, command_accel)

        history.append(
            {
                "time_s": round(t, 3),
                "ego_position_m": ego.position,
                "ego_speed_mps": ego.speed,
                "ego_accel_mps2": ego.acceleration,
                "lead_position_m": lead.position,
                "lead_speed_mps": lead.speed,
                "gap_m": gap,
                "desired_gap_m": telemetry["desired_gap"],
                "speed_error_mps": telemetry["speed_error"],
                "gap_error_m": telemetry["gap_error"],
                "mode": telemetry["mode"],
            }
        )

    return history


def summarize(history: list[dict]) -> dict:
    min_gap = min(row["gap_m"] for row in history)
    max_speed = max(row["ego_speed_mps"] for row in history)
    avg_gap_error = sum(abs(row["gap_error_m"]) for row in history) / len(history)
    gap_control_ratio = sum(1 for row in history if row["mode"] == "gap-control") / len(
        history
    )
    return {
        "min_gap_m": min_gap,
        "max_ego_speed_mps": max_speed,
        "avg_abs_gap_error_m": avg_gap_error,
        "gap_control_ratio": gap_control_ratio,
    }


def write_csv(history: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)


def plot_history(history: list[dict], path: Path) -> bool:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return False

    time = [row["time_s"] for row in history]
    ego_speed = [row["ego_speed_mps"] for row in history]
    lead_speed = [row["lead_speed_mps"] for row in history]
    gap = [row["gap_m"] for row in history]
    desired_gap = [row["desired_gap_m"] for row in history]

    fig, axes = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    axes[0].plot(time, ego_speed, label="ego speed")
    axes[0].plot(time, lead_speed, label="lead speed", linestyle="--")
    axes[0].set_ylabel("Speed (m/s)")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(time, gap, label="actual gap")
    axes[1].plot(time, desired_gap, label="desired gap", linestyle="--")
    axes[1].set_xlabel("Time (s)")
    axes[1].set_ylabel("Distance (m)")
    axes[1].legend()
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return True
