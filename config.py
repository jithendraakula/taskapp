import os

class Config:
    # Secret key for JWT token signing — change this in production!
    SECRET_KEY = "mysecretkey123"

    # JWT secret key
    JWT_SECRET_KEY = "jwtmysecretkey456"

    # SQLite database file path
    SQLALCHEMY_DATABASE_URI = "sqlite:///database.db"

    # Disable SQLAlchemy modification tracking (saves memory)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
