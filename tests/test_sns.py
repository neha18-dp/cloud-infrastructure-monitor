import aws.sns as sns_module


def test_send_alert_publishes_correct_message(monkeypatch):
    published_messages = []

    class FakeSNS:
        def publish(self, **kwargs):
            published_messages.append(kwargs)

    monkeypatch.setattr(
        sns_module,
        "sns",
        FakeSNS()
    )

    alerts = [
        ("test-server", "CPU usage exceeded threshold: 90%"),
        ("test-server", "Memory usage exceeded threshold: 95%")
    ]

    metrics = {
        "cpu_usage": 90,
        "memory_usage": 95,
        "disk_usage": 70,
        "uptime": "1 days, 2 hours, 30 minutes",
        "service_status": {
            "service": "python.exe",
            "status": "running"
        }
    }

    timestamp = "2026-12-15T10:00:00"

    sns_module.send_alert(alerts, metrics, timestamp)

    assert len(published_messages) == 1

    message = published_messages[0]

    assert message["TopicArn"] == sns_module.TOPIC_ARN
    assert message["Subject"] == "Cloud Monitor Alert - Infrastructure"

    assert "CPU usage exceeded threshold: 90%" in message["Message"]
    assert "Memory usage exceeded threshold: 95%" in message["Message"]
    assert "CPU Usage: 90%" in message["Message"]
    assert "Memory Usage: 95%" in message["Message"]
    assert "Disk Usage: 70%" in message["Message"]
    assert "python.exe - running" in message["Message"]
    assert timestamp in message["Message"]