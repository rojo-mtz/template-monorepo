from typing import ClassVar, Literal
from pydantic import Field, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
		env_file='../.env',
		env_ignore_empty=True,
		extra='ignore',
	)

	APP_ENV: Literal['dev', 'prd'] = Field(default='dev', validate_default=True)

	POSTGRES_SERVER: str = Field(default='', min_length=1, validate_default=True)
	POSTGRES_PORT: int = Field(default=5432, validate_default=True)
	POSTGRES_DB: str = Field(default='', min_length=1, validate_default=True)
	POSTGRES_USER: str = Field(default='', min_length=1, validate_default=True)
	POSTGRES_PASSWORD: str = Field(default='', min_length=1, validate_default=True)

	CLERK_SECRET_KEY: str = Field(default='', min_length=1, validate_default=True)

	# MinIO Configuration
	S3_ENDPOINT: str = Field(default='127.0.0.1:9000', validate_default=True)
	S3_ACCESS_KEY: str = Field(default='', min_length=1, validate_default=True)
	S3_SECRET_KEY: str = Field(default='', min_length=1, validate_default=True)
	S3_USE_SSL: bool = Field(default=False, validate_default=True)

	@computed_field
	@property
	def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
		return PostgresDsn.build(
			scheme='postgresql+psycopg',
			host=self.POSTGRES_SERVER,
			port=self.POSTGRES_PORT,
			path=self.POSTGRES_DB,
			username=self.POSTGRES_USER,
			password=self.POSTGRES_PASSWORD,
		)


settings = Settings()
