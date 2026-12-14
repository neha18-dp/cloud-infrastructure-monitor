
import monitoring.collector as collector


def test_get_cpu_usage(monkeypatch):
    monkeypatch.setattr(
        collector.psutil,
        "cpu_percent",
        lambda interval: 45.678
    )

    assert collector.get_cpu_usage() == 45.68


def test_get_memory_usage(monkeypatch):
    class FakeMemory:
        percent = 62.345

    monkeypatch.setattr(
        collector.psutil,
        "virtual_memory",
        lambda: FakeMemory()
    )

    assert collector.get_memory_usage() == 62.34


def test_get_disk_usage(monkeypatch):
    class FakeDisk:
        percent = 78.456

    def fake_disk_usage(path):
        assert path == "C:\\"
        return FakeDisk()

    monkeypatch.setattr(
        collector.psutil,
        "disk_usage",
        fake_disk_usage
    )

    assert collector.get_disk_usage() == 78.46


def test_get_uptime(monkeypatch):
    monkeypatch.setattr(collector.time, "time", lambda: 100000)
    monkeypatch.setattr(collector.psutil, "boot_time", lambda: 1000)

    assert collector.get_uptime() == "1 days, 3 hours, 30 minutes"


def test_collect_metrics(monkeypatch):
    monkeypatch.setattr(collector, "get_cpu_usage", lambda: 45.5)
    monkeypatch.setattr(collector, "get_memory_usage", lambda: 60.5)
    monkeypatch.setattr(collector, "get_disk_usage", lambda: 70.5)
    monkeypatch.setattr(
        collector,
        "get_uptime",
        lambda: "1 days, 2 hours, 30 minutes"
    )

    metrics = collector.collect_metrics()

    assert metrics == {
        "cpu_usage": 45.5,
        "memory_usage": 60.5,
        "disk_usage": 70.5,
        "uptime": "1 days, 2 hours, 30 minutes"
    }
