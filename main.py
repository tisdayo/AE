from pathlib import Path

from acc_project.simulation import (
    SimulationConfig,
    plot_history,
    run_simulation,
    summarize,
    write_csv,
)


def main() -> None:
    config = SimulationConfig()
    history = run_simulation(config)
    metrics = summarize(history)

    output_dir = Path(__file__).resolve().parent / "outputs"
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "acc_results.csv"
    figure_path = output_dir / "acc_simulation.png"
    write_csv(history, csv_path)
    plotted = plot_history(history, figure_path)

    print("ACC simulation finished.")
    print(f"Saved trajectory data to: {csv_path}")
    if plotted:
        print(f"Saved figure to: {figure_path}")
    else:
        print("matplotlib not found, skipped figure export.")

    print("\nKey metrics:")
    for key, value in metrics.items():
        if isinstance(value, float):
            print(f"- {key}: {value:.3f}")
        else:
            print(f"- {key}: {value}")


if __name__ == "__main__":
    main()
