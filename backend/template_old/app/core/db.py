from sqlmodel import create_engine

from app.core.config import settings
import app.models  # noqa

engine = create_engine(str(settings.SQLALCHEMY_DATABASE_URI), echo=True)
