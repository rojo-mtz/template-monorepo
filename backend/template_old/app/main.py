from typing import Annotated
from datetime import datetime
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import select
from ulid import ULID

from app.core.auth import get_current_user_id
from app.core.config import settings
from app.core.storage import generate_upload_url
from app.models import FileUpload, FileUploadStatus, TrialBalance
from app.deps import SessionDep

app = FastAPI()

# CORS Configuration
if settings.APP_ENV == 'dev':
	allowed_origins = ['http://localhost:3000', 'http://127.0.0.1:3000']
else:  # production
	allowed_origins = ['https://monthly-poc.up.railway.app']

app.add_middleware(
	CORSMiddleware,
	allow_origins=allowed_origins,
	allow_credentials=True,
	allow_methods=['*'],
	allow_headers=['*'],
)


# API Models
class FileUploadRequest(BaseModel):
	original_filename: str
	expected_content_type: str | None = None


class FileUploadResponse(BaseModel):
	upload_url: str
	upload_token: str
	storage_key: str


class CreateTrialBalanceRequest(BaseModel):
	upload_token: str


class UpdateFileUploadStatusRequest(BaseModel):
	actual_file_size: int | None = None
	actual_content_type: str | None = None


class FileUploadStatusResponse(BaseModel):
	id: str
	upload_token: str
	storage_key: str
	status: str
	original_filename: str
	expected_content_type: str | None
	actual_file_size: int | None
	actual_content_type: str | None
	created_at: datetime
	created_by_id: str


class TrialBalanceResponse(BaseModel):
	id: str
	created_at: datetime
	updated_at: datetime
	processing_status: str
	created_by_id: str
	uploaded_file_id: str
	uploaded_file_name: str
	uploaded_file_size: int | None


class HealthCheckResponse(BaseModel):
	status: str
	timestamp: datetime
	environment: str
	checks: dict[str, str]


@app.get('/settings')
async def root():
	return settings.model_dump(mode='json')


@app.get('/healthz', response_model=HealthCheckResponse)
async def health_check(db: SessionDep) -> HealthCheckResponse:
	"""
	Health check endpoint for deployment verification.

	Checks the status of critical application components including
	database connectivity and returns overall application health.
	"""
	checks: dict[str, str] = {}
	overall_status = 'ok'

	# Check database connectivity
	try:
		# Simple query to test database connection
		result = db.exec(select(1)).first()
		if result == 1:
			checks['database'] = 'ok'
		else:
			checks['database'] = 'fail'
			overall_status = 'fail'
	except Exception as _:
		checks['database'] = 'fail'
		overall_status = 'fail'

	# API check (if we're responding, API is working)
	checks['api'] = 'ok'

	# Create response
	response = HealthCheckResponse(
		status=overall_status,
		timestamp=datetime.now(),
		environment=settings.APP_ENV,
		checks=checks,
	)

	# Return appropriate HTTP status code
	if overall_status == 'fail':
		raise HTTPException(status_code=503, detail=response.model_dump())

	return response


@app.post('/files/upload-url', response_model=FileUploadResponse, status_code=201)
async def create_upload_url(
	upload_request: FileUploadRequest,
	db: SessionDep,
	user_id: Annotated[str, Depends(get_current_user_id)],
) -> FileUploadResponse:
	"""
	Generate a presigned upload URL and create a file upload record.

	This endpoint creates a new file upload record in the database and generates
	a presigned URL that allows the client to upload the file directly to MinIO.
	"""
	try:
		# Generate unique identifiers
		upload_token = str(ULID())
		ulid_for_storage = str(ULID())
		storage_key = f'{ulid_for_storage}_{upload_request.original_filename}'

		# Create file upload record
		file_upload = FileUpload(
			upload_token=upload_token,
			storage_key=storage_key,
			status=FileUploadStatus.PENDING,
			original_filename=upload_request.original_filename,
			expected_content_type=upload_request.expected_content_type,
			created_by_id=user_id,
		)

		# Add to database session
		db.add(file_upload)

		# Generate presigned upload URL
		upload_url = generate_upload_url(storage_key)

		# Commit the database transaction
		db.commit()

		return FileUploadResponse(
			upload_url=upload_url, upload_token=upload_token, storage_key=storage_key
		)

	except Exception as e:
		db.rollback()
		raise HTTPException(status_code=500, detail=f'Failed to create upload URL: {str(e)}')


@app.patch('/files/{upload_token}/status', response_model=FileUploadStatusResponse)
async def update_file_upload_status(
	upload_token: str,
	request: UpdateFileUploadStatusRequest,
	db: SessionDep,
	user_id: Annotated[str, Depends(get_current_user_id)],
) -> FileUploadStatusResponse:
	"""
	Update a file upload's status to UPLOADED after successful upload to storage.

	This endpoint marks a file as successfully uploaded and optionally captures
	actual file metadata (size, content type) from the storage system.
	"""
	try:
		# Find the file upload by token
		file_upload_statement = select(FileUpload).where(FileUpload.upload_token == upload_token)
		file_upload = db.exec(file_upload_statement).first()

		# Validate file upload exists
		if not file_upload:
			raise HTTPException(
				status_code=404, detail=f'File upload with token {upload_token} not found'
			)

		# Validate file belongs to authenticated user
		if file_upload.created_by_id != user_id:
			raise HTTPException(
				status_code=403, detail='You do not have permission to access this file'
			)

		# Validate file status is ready for update
		if file_upload.status != FileUploadStatus.PENDING:
			raise HTTPException(
				status_code=400,
				detail=f'File cannot be updated from current status: {file_upload.status.value}',
			)

		# Update file upload status and metadata
		file_upload.status = FileUploadStatus.UPLOADED
		if request.actual_file_size is not None:
			file_upload.actual_file_size = request.actual_file_size
		if request.actual_content_type is not None:
			file_upload.actual_content_type = request.actual_content_type

		db.add(file_upload)
		db.commit()
		db.refresh(file_upload)

		return FileUploadStatusResponse(
			id=file_upload.id,
			upload_token=file_upload.upload_token,
			storage_key=file_upload.storage_key,
			status=file_upload.status.value,
			original_filename=file_upload.original_filename,
			expected_content_type=file_upload.expected_content_type,
			actual_file_size=file_upload.actual_file_size,
			actual_content_type=file_upload.actual_content_type,
			created_at=file_upload.created_at,
			created_by_id=file_upload.created_by_id,
		)

	except HTTPException:
		db.rollback()
		raise
	except Exception as e:
		db.rollback()
		raise HTTPException(
			status_code=500, detail=f'Failed to update file upload status: {str(e)}'
		)


@app.get('/trial-balances', response_model=list[TrialBalanceResponse])
async def get_trial_balances(
	db: SessionDep,
	user_id: Annotated[str, Depends(get_current_user_id)],
) -> list[TrialBalanceResponse]:
	"""
	Get all trial balances for the authenticated user.

	Returns a list of trial balances with their associated file upload details.
	"""
	# Query with join to get file details
	statement = (
		select(TrialBalance, FileUpload)
		.join(FileUpload)
		.where(TrialBalance.created_by_id == user_id)
	)

	results = db.exec(statement).all()

	# Map to response model
	return [
		TrialBalanceResponse(
			id=trial_balance.id,
			created_at=trial_balance.created_at,
			updated_at=trial_balance.updated_at,
			processing_status=trial_balance.processing_status.value,
			created_by_id=trial_balance.created_by_id,
			uploaded_file_id=file_upload.id,
			uploaded_file_name=file_upload.original_filename,
			uploaded_file_size=file_upload.actual_file_size,
		)
		for trial_balance, file_upload in results
	]


@app.post('/trial-balances', response_model=TrialBalanceResponse, status_code=201)
async def create_trial_balance(
	request: CreateTrialBalanceRequest,
	db: SessionDep,
	user_id: Annotated[str, Depends(get_current_user_id)],
) -> TrialBalanceResponse:
	"""
	Create a new trial balance record from an uploaded file.

	This endpoint validates that the uploaded file exists, belongs to the authenticated user,
	and is ready for processing, then creates a trial balance record and marks the file as completed.
	"""
	try:
		# Find the file upload by token
		file_upload_statement = select(FileUpload).where(
			FileUpload.upload_token == request.upload_token
		)
		file_upload = db.exec(file_upload_statement).first()

		# Validate file upload exists
		if not file_upload:
			raise HTTPException(
				status_code=404, detail=f'File upload with token {request.upload_token} not found'
			)

		# Validate file belongs to authenticated user
		if file_upload.created_by_id != user_id:
			raise HTTPException(
				status_code=403, detail='You do not have permission to access this file'
			)

		# Validate file status is ready for processing
		if file_upload.status != FileUploadStatus.UPLOADED:
			raise HTTPException(
				status_code=400,
				detail=f'File is not ready for processing. Current status: {file_upload.status.value}',
			)

		# Create trial balance record
		trial_balance = TrialBalance(
			created_by_id=user_id,
			file_upload_id=file_upload.id,
		)
		db.add(trial_balance)

		# Update file upload status to completed
		file_upload.status = FileUploadStatus.COMPLETED
		db.add(file_upload)

		# Commit transaction
		db.commit()

		# Refresh to get updated data
		db.refresh(trial_balance)
		db.refresh(file_upload)

		return TrialBalanceResponse(
			id=trial_balance.id,
			created_at=trial_balance.created_at,
			updated_at=trial_balance.updated_at,
			processing_status=trial_balance.processing_status.value,
			created_by_id=trial_balance.created_by_id,
			uploaded_file_id=file_upload.id,
			uploaded_file_name=file_upload.original_filename,
			uploaded_file_size=file_upload.actual_file_size,
		)

	except HTTPException:
		db.rollback()
		raise
	except Exception as e:
		db.rollback()
		raise HTTPException(status_code=500, detail=f'Failed to create trial balance: {str(e)}')
