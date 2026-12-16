
from datetime import datetime

from config.config import SERVER_ID

from monitoring.collector import collect_metrics
from monitoring.service_checker import get_service_status
from monitoring.logger import setup_logger
from monitoring.threshold import check_thresholds
from models.metrics import SystemMetrics
from aws.dynamodb import save_metrics
from aws.sns import send_alert


logger = setup_logger()



def main():
    try:
        # Collect metrics
        metrics = collect_metrics()
        service_status = get_service_status("python.exe")

        metrics["service_status"] = service_status
        timestamp = datetime.now().isoformat()

        # Validate metrics before saving
        alerts = check_thresholds(metrics)

        system_metric = SystemMetrics(
            server_id=SERVER_ID,
            timestamp=timestamp,
            cpu_usage=metrics["cpu_usage"],
            memory_usage=metrics["memory_usage"],
            disk_usage=metrics["disk_usage"],
            uptime=metrics["uptime"],
            service_status=service_status
        )

        # Store monitoring record
        save_metrics(system_metric)

        logger.info(
            f"Monitoring snapshot collected for {SERVER_ID}"
        )
        logger.info(f"CPU Usage: {system_metric.cpu_usage}%")
        logger.info(f"Memory Usage: {system_metric.memory_usage}%")
        logger.info(f"Disk Usage: {system_metric.disk_usage}%")

        logger.info(
            f"Service {service_status['service']}: "
            f"{service_status['status']}"
        )

        print(system_metric)

        # Process alerts
        for alert in alerts:
            logger.warning(alert)
            print(alert)

        if alerts:
            all_alerts = [(SERVER_ID, alert) for alert in alerts]
            send_alert(all_alerts, metrics, timestamp)

    except Exception:
        logger.exception(
            f"Monitoring failed for server {SERVER_ID}"
        )
        raise



if __name__ == "__main__":
    main()
