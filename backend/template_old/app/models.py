from typing import Any, List
from datetime import datetime, timezone
import enum

from ulid import ULID
from sqlmodel import Field, Relationship, SQLModel


class FileUploadStatus(str, enum.Enum):
	"""Enum for generic file upload status"""

	PENDING = 'pending'  # Upload URL generated, waiting for file
	UPLOADED = 'uploaded'  # File uploaded to MinIO, pending completion
	COMPLETED = 'completed'  # Referenced by business entity successfully
	FAILED = 'failed'  # Upload failed or expired
	EXPIRED = 'expired'  # Upload URL expired before use


def enum_values(enum_class: type[enum.Enum]) -> List[Any]:
	"""Get values for enum."""
	return [status.value for status in enum_class]


class FileUpload(SQLModel, table=True):
	"""Generic model for tracking file uploads"""

	__tablename__ = 'file_uploads'

	# Primary key
	id: str = Field(
		default_factory=lambda: str(ULID()), primary_key=True, description='Unique identifier for the file upload'
	)

	# Upload tracking (completely generic)
	upload_token: str = Field(
		unique=True, index=True, description='Token for frontend to reference this upload'
	)
	storage_key: str = Field(
		unique=True, index=True, description='MinIO object key where file is stored'
	)
	status: FileUploadStatus = Field(
		default=FileUploadStatus.PENDING,
		index=True,
		nullable=False,
		description='Current status of the upload',
	)

	# Generic file metadata
	original_filename: str = Field(description='Original name of the uploaded file')
	expected_content_type: str | None = Field(
		default=None, description='Expected MIME type of the file'
	)
	actual_file_size: int | None = Field(
		default=None, ge=0, description='Actual size of the uploaded file in bytes'
	)
	actual_content_type: str | None = Field(
		default=None, description='Actual MIME type of the uploaded file'
	)

	# Generic timestamps
	created_at: datetime = Field(
		default_factory=lambda: datetime.now(timezone.utc),
		description='When the upload record was created',
	)

	# Generic audit
	created_by_id: str = Field(index=True, description='Clerk user ID who initiated the upload')


class ProcessingStatus(str, enum.Enum):
	"""Enum for trial balance processing status"""

	PENDING = 'pending'
	PROCESSING = 'processing'
	SUCCESS = 'success'
	FAILED = 'failed'


class TrialBalance(SQLModel, table=True):
	__tablename__ = 'trial_balances'  # noqa

	# Primary Key
	id: str = Field(
		default_factory=lambda: str(ULID()),
		primary_key=True,
		description='Unique identifier for the trial balance record',
	)

	# Timestamps
	created_at: datetime = Field(
		default_factory=lambda: datetime.now(timezone.utc),
		nullable=False,
		description='When the record was created',
	)
	updated_at: datetime = Field(
		default_factory=lambda: datetime.now(timezone.utc),
		nullable=False,
		sa_column_kwargs={'onupdate': lambda: datetime.now(timezone.utc)},
		description='When the record was last updated',
	)

	# Processing Status
	processing_status: ProcessingStatus = Field(
		default=ProcessingStatus.PENDING,
		nullable=False,
		index=True,  # Add index for status queries
		description='Current processing status of the trial balance',
	)

	# Status Change Timestamps
	processing_started_at: datetime | None = Field(
		default=None, description='When processing started'
	)
	processing_completed_at: datetime | None = Field(
		default=None, description='When processing completed (success or failure)'
	)
	failed_at: datetime | None = Field(
		default=None, description='When processing failed (if applicable)'
	)

	# Audit Data
	created_by_id: str = Field(
		nullable=False, index=True, description='Clerk user ID of the creator'
	)
	updated_by_id: str | None = Field(
		default=None, description='Clerk user ID of the last user to update'
	)

	# Uploaded File
	file_upload_id: str = Field(
		foreign_key='file_uploads.id', description='Reference to the uploaded file'
	)
	file_upload: FileUpload = Relationship()
