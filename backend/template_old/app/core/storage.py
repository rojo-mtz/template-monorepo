from datetime import timedelta
from typing import Any
import logging

from minio import Minio
from minio.error import S3Error

from app.core.config import settings

logger = logging.getLogger(__name__)

# Hardcoded bucket name as requested
BUCKET_NAME = 'uploads'


def get_minio_client() -> Minio:
	"""
	Initialize and return a MinIO client instance.

	Returns:
	    Minio: Configured MinIO client

	Raises:
	    Exception: If MinIO client initialization fails
	"""
	try:
		client = Minio(
			endpoint=settings.S3_ENDPOINT,
			access_key=settings.S3_ACCESS_KEY,
			secret_key=settings.S3_SECRET_KEY,
			secure=settings.S3_USE_SSL,
		)
		logger.info(
			f'MinIO client initialized for endpoint: {settings.S3_ENDPOINT} (SSL: {settings.S3_USE_SSL})'
		)
		return client
	except Exception as e:
		logger.error(f'Failed to initialize MinIO client: {e}')
		raise


def generate_upload_url(object_key: str, expires_hours: int = 2) -> str:
	"""
	Generate a presigned URL for uploading an object to MinIO.

	Args:
	    object_key: The key/path for the object in the bucket
	    expires_hours: URL expiration time in hours (default: 2 hours)

	Returns:
	    str: Presigned PUT URL for uploading the object

	Raises:
	    S3Error: If MinIO operation fails
	    Exception: If URL generation fails
	"""
	try:
		client = get_minio_client()

		# Generate presigned PUT URL
		url = client.presigned_put_object(
			bucket_name=BUCKET_NAME, object_name=object_key, expires=timedelta(hours=expires_hours)
		)

		logger.info(
			f'Generated upload URL for object: {object_key}, expires in {expires_hours} hours'
		)
		return url

	except S3Error as e:
		logger.error(f'MinIO S3Error generating upload URL for {object_key}: {e}')
		raise
	except Exception as e:
		logger.error(f'Failed to generate upload URL for {object_key}: {e}')
		raise


def generate_download_url(object_key: str, expires_hours: int = 24) -> str:
	"""
	Generate a presigned URL for downloading an object from MinIO.

	Args:
	    object_key: The key/path for the object in the bucket
	    expires_hours: URL expiration time in hours (default: 24 hours)

	Returns:
	    str: Presigned GET URL for downloading the object

	Raises:
	    S3Error: If MinIO operation fails
	    Exception: If URL generation fails
	"""
	try:
		client = get_minio_client()

		# Generate presigned GET URL
		url = client.presigned_get_object(
			bucket_name=BUCKET_NAME, object_name=object_key, expires=timedelta(hours=expires_hours)
		)

		logger.info(
			f'Generated download URL for object: {object_key}, expires in {expires_hours} hours'
		)
		return url

	except S3Error as e:
		logger.error(f'MinIO S3Error generating download URL for {object_key}: {e}')
		raise
	except Exception as e:
		logger.error(f'Failed to generate download URL for {object_key}: {e}')
		raise


def check_object_exists(object_key: str) -> bool:
	"""
	Check if an object exists in the MinIO bucket.

	Args:
	    object_key: The key/path for the object in the bucket

	Returns:
	    bool: True if object exists, False otherwise
	"""
	try:
		client = get_minio_client()

		# Try to get object info - will raise exception if not found
		_ = client.stat_object(BUCKET_NAME, object_key)
		return True

	except S3Error as e:
		if e.code == 'NoSuchKey':
			return False
		logger.error(f'MinIO S3Error checking object existence for {object_key}: {e}')
		raise
	except Exception as e:
		logger.error(f'Failed to check object existence for {object_key}: {e}')
		raise


def get_object_info(object_key: str) -> dict[str, Any] | None:
	"""
	Get metadata information about an object in MinIO.

	Args:
	    object_key: The key/path for the object in the bucket

	Returns:
	    dict: Object metadata information or None if not found
	"""
	try:
		client = get_minio_client()

		# Get object info
		stat = client.stat_object(BUCKET_NAME, object_key)

		return {
			'object_name': stat.object_name,
			'size': stat.size,
			'etag': stat.etag,
			'last_modified': stat.last_modified,
			'content_type': stat.content_type,
			'metadata': stat.metadata,
		}

	except S3Error as e:
		if e.code == 'NoSuchKey':
			logger.info(f'Object not found: {object_key}')
			return None
		logger.error(f'MinIO S3Error getting object info for {object_key}: {e}')
		raise
	except Exception as e:
		logger.error(f'Failed to get object info for {object_key}: {e}')
		raise
