import logging
import sys
import watchtower
import boto3
from app.core.config import settings

def setup_logging():
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("libops")

    # Skip CloudWatch during pytest runs to avoid blocking on network calls
    if "pytest" in sys.modules:
        logger.info("Pytest detected. CloudWatch logging disabled.")
        return logger

    # Attach CloudWatch handler when explicit credentials are set or in production (EC2 IAM role)
    if (settings.aws_access_key_id and settings.aws_secret_access_key) or not settings.debug:
        try:
            client_kwargs: dict[str, str] = {"region_name": settings.aws_region}
            if settings.aws_access_key_id and settings.aws_secret_access_key:
                client_kwargs["aws_access_key_id"] = settings.aws_access_key_id
                client_kwargs["aws_secret_access_key"] = settings.aws_secret_access_key

            boto3_client = boto3.client("logs", **client_kwargs)
            cw_handler = watchtower.CloudWatchLogHandler(
                log_group_name="LibOps-Backend-Logs",
                log_stream_name="api-stream",
                boto3_client=boto3_client,
                create_log_group=False,
                send_interval=5,
            )
            logger.addHandler(cw_handler)
            logger.info("CloudWatch logging initialized.")
        except Exception as e:
            logger.warning(f"Failed to initialize CloudWatch logging: {e}")
    else:
        logger.info("CloudWatch logging disabled in debug mode without AWS credentials.")
        
    return logger

logger = setup_logging()
