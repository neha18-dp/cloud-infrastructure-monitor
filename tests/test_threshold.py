
from monitoring.threshold import check_thresholds


def test_normal_metrics():
    metrics = {
        "cpu_usage": 50,
        "memory_usage": 60,
        "disk_usage": 70
    }

    alerts = check_thresholds(metrics)

    assert alerts == []


def test_cpu_threshold_exceeded():
    metrics = {
        "cpu_usage": 90,
        "memory_usage": 60,
        "disk_usage": 70
    }

    alerts = check_thresholds(metrics)

    assert len(alerts) == 1
    assert "CPU usage exceeded threshold" in alerts[0]


def test_memory_threshold_exceeded():
    metrics = {
        "cpu_usage": 50,
        "memory_usage": 90,
        "disk_usage": 70
    }

    alerts = check_thresholds(metrics)

    assert len(alerts) == 1
    assert "Memory usage exceeded threshold" in alerts[0]


def test_disk_threshold_exceeded():
    metrics = {
        "cpu_usage": 50,
        "memory_usage": 60,
        "disk_usage": 95
    }

    alerts = check_thresholds(metrics)

    assert len(alerts) == 1
    assert "Disk usage exceeded threshold" in alerts[0]


def test_multiple_thresholds_exceeded():
    metrics = {
        "cpu_usage": 95,
        "memory_usage": 90,
        "disk_usage": 95
    }

    alerts = check_thresholds(metrics)

    assert len(alerts) == 3


def test_metrics_at_exact_thresholds():
    metrics = {
        "cpu_usage": 80,
        "memory_usage": 80,
        "disk_usage": 85
    }

    alerts = check_thresholds(metrics)

    assert alerts == []



import pytest


@pytest.mark.parametrize(
    "metrics",
    [
        # Missing metrics
        {"memory_usage": 50, "disk_usage": 60},
        {"cpu_usage": 50, "disk_usage": 60},
        {"cpu_usage": 50, "memory_usage": 60},

        # Invalid CPU values
        {"cpu_usage": None, "memory_usage": 50, "disk_usage": 60},
        {"cpu_usage": "90", "memory_usage": 50, "disk_usage": 60},
        {"cpu_usage": -1, "memory_usage": 50, "disk_usage": 60},
        {"cpu_usage": 101, "memory_usage": 50, "disk_usage": 60},
        {"cpu_usage": True, "memory_usage": 50, "disk_usage": 60},

        # Invalid memory values
        {"cpu_usage": 50, "memory_usage": None, "disk_usage": 60},
        {"cpu_usage": 50, "memory_usage": "90", "disk_usage": 60},
        {"cpu_usage": 50, "memory_usage": -1, "disk_usage": 60},
        {"cpu_usage": 50, "memory_usage": 101, "disk_usage": 60},
        {"cpu_usage": 50, "memory_usage": True, "disk_usage": 60},

        # Invalid disk values
        {"cpu_usage": 50, "memory_usage": 60, "disk_usage": None},
        {"cpu_usage": 50, "memory_usage": 60, "disk_usage": "90"},
        {"cpu_usage": 50, "memory_usage": 60, "disk_usage": -1},
        {"cpu_usage": 50, "memory_usage": 60, "disk_usage": 101},
        {"cpu_usage": 50, "memory_usage": 60, "disk_usage": True},
    ],
)
def test_invalid_metrics_raise_value_error(metrics):
    with pytest.raises(ValueError):
        check_thresholds(metrics)


def test_valid_minimum_and_maximum_metrics():
    metrics = {
        "cpu_usage": 0,
        "memory_usage": 100,
        "disk_usage": 100
    }

    alerts = check_thresholds(metrics)

    assert len(alerts) == 2