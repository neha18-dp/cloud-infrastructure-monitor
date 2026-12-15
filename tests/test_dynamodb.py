from decimal import Decimal
from unittest.mock import MagicMock

import aws.dynamodb as dynamodb_module
from models.metrics import SystemMetrics


def test_save_metrics_calls_dynamodb_with_correct_data(monkeypatch):
    mock_table = MagicMock()

    monkeypatch.setattr(
        dynamodb_module,
        "table",
        mock_table
    )

    metric = SystemMetrics(
        server_id="test-server",
        timestamp="2026-12-15T10:00:00",
        cpu_usage=45.5,
        memory_usage=60.5,
        disk_usage=70.5,
        uptime="1 days, 2 hours, 30 minutes",
        service_status={
            "service": "python.exe",
            "status": "running"
        }
    )

    dynamodb_module.save_metrics(metric)

    mock_table.put_item.assert_called_once_with(
        Item={
            "server_id": "test-server",
            "timestamp": "2026-12-15T10:00:00",
            "cpu_usage": Decimal("45.5"),
            "memory_usage": Decimal("60.5"),
            "disk_usage": Decimal("70.5"),
            "uptime": "1 days, 2 hours, 30 minutes",
            "service_status": "running"
        }
    )