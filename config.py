import os
from datetime import timedelta

class Config:
    
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'healthybite-super-secret-key-2025-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///healthybite.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET')
    
    
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    AWS_REGION = os.environ.get('AWS_REGION') or 'us-east-1'
    S3_BUCKET_NAME = os.environ.get('S3_BUCKET_NAME') or 'healthybite-images-dev'
    
    
    APP_NAME = "HealthyBite"
    APP_VERSION = "2.0"
    ITEMS_PER_PAGE = 12
    
    
    RECOMMENDATION_ACCURACY = 0.85
    
    
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False
    EXPLAIN_TEMPLATE_LOADING = False

class ProductionConfig(Config):
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}