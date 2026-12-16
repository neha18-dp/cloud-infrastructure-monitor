import main as main_module


def test_main_without_alerts(monkeypatch):
    saved_metrics = []
    alert_calls = []

    metrics = {
        "cpu_usage": 40,
        "memory_usage": 50,
        "disk_usage": 60,
        "uptime": "1 days, 2 hours, 30 minutes"
    }

    service_status = {
        "service": "python.exe",
        "status": "running"
    }

    monkeypatch.setattr(
        main_module, "collect_metrics",
        lambda: metrics.copy()
    )

    monkeypatch.setattr(
        main_module, "get_service_status",
        lambda name: service_status
    )

    monkeypatch.setattr(
        main_module, "save_metrics",
        lambda metric: saved_metrics.append(metric)
    )

    monkeypatch.setattr(
        main_module, "check_thresholds",
        lambda metrics: []
    )

    monkeypatch.setattr(
        main_module, "send_alert",
        lambda *args: alert_calls.append(args)
    )

    monkeypatch.setattr(
        main_module.logger, "info",
        lambda message: None
    )

    monkeypatch.setattr(
        main_module, "print",
        lambda *args: None,
        raising=False
    )

    main_module.main()

    assert len(saved_metrics) == 1
    assert saved_metrics[0].cpu_usage == 40
    assert saved_metrics[0].memory_usage == 50
    assert saved_metrics[0].disk_usage == 60
    assert saved_metrics[0].service_status == service_status

    assert len(alert_calls) == 0



def test_main_with_alerts(monkeypatch):
    saved_metrics = []
    alert_calls = []

    metrics = {
        "cpu_usage": 90,
        "memory_usage": 95,
        "disk_usage": 60,
        "uptime": "1 days, 2 hours, 30 minutes"
    }

    service_status = {
        "service": "python.exe",
        "status": "running"
    }

    alerts = [
        "CPU usage exceeded threshold: 90%",
        "Memory usage exceeded threshold: 95%"
    ]

    monkeypatch.setattr(
        main_module, "collect_metrics",
        lambda: metrics.copy()
    )

    monkeypatch.setattr(
        main_module, "get_service_status",
        lambda name: service_status
    )

    monkeypatch.setattr(
        main_module, "save_metrics",
        lambda metric: saved_metrics.append(metric)
    )

    monkeypatch.setattr(
        main_module, "check_thresholds",
        lambda metrics: alerts
    )

    monkeypatch.setattr(
        main_module, "send_alert",
        lambda *args: alert_calls.append(args)
    )

    monkeypatch.setattr(
        main_module.logger, "info",
        lambda message: None
    )

    monkeypatch.setattr(
        main_module.logger, "warning",
        lambda message: None
    )

    monkeypatch.setattr(
        main_module, "print",
        lambda *args: None,
        raising=False
    )

    main_module.main()

    assert len(saved_metrics) == 1
    assert len(alert_calls) == 1

    sent_alerts, sent_metrics, timestamp = alert_calls[0]

    assert sent_alerts == [
        (main_module.SERVER_ID, alert)
        for alert in alerts
    ]

    assert sent_metrics["service_status"] == service_status
    assert sent_metrics["cpu_usage"] == 90
    assert sent_metrics["memory_usage"] == 95
    assert timestamp

def test_main_does_not_save_invalid_metrics(monkeypatch):
    save_calls = []

    invalid_metrics = {
        "cpu_usage": 150,
        "memory_usage": 50,
        "disk_usage": 60,
        "uptime": "1 days, 2 hours, 30 minutes"
    }

    monkeypatch.setattr(
        main_module, "collect_metrics",
        lambda: invalid_metrics.copy()
    )

    monkeypatch.setattr(
        main_module, "get_service_status",
        lambda name: {
            "service": "python.exe",
            "status": "running"
        }
    )

    monkeypatch.setattr(
        main_module, "save_metrics",
        lambda metric: save_calls.append(metric)
    )

    import pytest

    with pytest.raises(ValueError):
        main_module.main()

    assert len(save_calls) == 0