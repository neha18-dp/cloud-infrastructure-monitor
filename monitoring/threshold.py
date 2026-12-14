
CPU_THRESHOLD = 80
MEMORY_THRESHOLD = 80
DISK_THRESHOLD = 85


def check_thresholds(metrics: dict) -> list:
    """
    Validate resource metrics and check configured thresholds.

    Raises:
        ValueError: If metrics are missing or invalid.

    Returns:
        list: List of alert messages.
    """

    metric_thresholds = {
        "cpu_usage": CPU_THRESHOLD,
        "memory_usage": MEMORY_THRESHOLD,
        "disk_usage": DISK_THRESHOLD,
    }

    if not isinstance(metrics, dict):
        raise ValueError("Metrics must be provided as a dictionary.")

    for metric_name in metric_thresholds:
        if metric_name not in metrics:
            raise ValueError(
                f"Missing required metric: {metric_name}"
            )

        value = metrics[metric_name]

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(
                f"{metric_name} must be a numeric value."
            )

        if not 0 <= value <= 100:
            raise ValueError(
                f"{metric_name} must be between 0 and 100."
            )

    alerts = []

    if metrics["cpu_usage"] > CPU_THRESHOLD:
        alerts.append(
            f"CPU usage exceeded threshold: {metrics['cpu_usage']}%"
        )

    if metrics["memory_usage"] > MEMORY_THRESHOLD:
        alerts.append(
            f"Memory usage exceeded threshold: {metrics['memory_usage']}%"
        )

    if metrics["disk_usage"] > DISK_THRESHOLD:
        alerts.append(
            f"Disk usage exceeded threshold: {metrics['disk_usage']}%"
        )

    return alerts