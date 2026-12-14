import monitoring.service_checker as service_checker


def test_process_is_running(monkeypatch):
    class FakeProcess:
        info = {"name": "python.exe"}

    monkeypatch.setattr(
        service_checker.psutil,
        "process_iter",
        lambda attrs: [FakeProcess()]
    )

    assert service_checker.is_process_running("python.exe") is True


def test_process_is_not_running(monkeypatch):
    monkeypatch.setattr(
        service_checker.psutil,
        "process_iter",
        lambda attrs: []
    )

    assert service_checker.is_process_running("python.exe") is False


def test_process_name_is_case_insensitive(monkeypatch):
    class FakeProcess:
        info = {"name": "Python.EXE"}

    monkeypatch.setattr(
        service_checker.psutil,
        "process_iter",
        lambda attrs: [FakeProcess()]
    )

    assert service_checker.is_process_running("python.exe") is True


def test_get_service_status_running(monkeypatch):
    monkeypatch.setattr(
        service_checker,
        "is_process_running",
        lambda name: True
    )

    assert service_checker.get_service_status("python.exe") == {
        "service": "python.exe",
        "status": "running"
    }


def test_get_service_status_stopped(monkeypatch):
    monkeypatch.setattr(
        service_checker,
        "is_process_running",
        lambda name: False
    )

    assert service_checker.get_service_status("python.exe") == {
        "service": "python.exe",
        "status": "stopped"
    }
    