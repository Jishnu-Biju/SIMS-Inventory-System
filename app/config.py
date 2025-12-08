import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Security: Secret key for session signing and CSRF protection
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-please-change'
    
    # Database: SQLAlchemy configuration
    # Format: mysql+mysqlconnector://user:password@host/db_name
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{os.environ.get('DB_USER')}:"
        f"{os.environ.get('DB_PASSWORD')}@"
        f"{os.environ.get('DB_HOST')}/"
        f"{os.environ.get('DB_NAME')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False