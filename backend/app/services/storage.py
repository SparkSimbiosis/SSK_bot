"""
Storage service for file uploads (S3 compatible)
"""
import os
import boto3
from botocore.exceptions import ClientError
from app.config import settings
from typing import Optional


def upload_to_s3(file_path: str, s3_key: str) -> str:
    """
    Загрузка файла в S3-совместимое хранилище.
    В режиме разработки файлы сохраняются локально.
    """
    if not settings.AWS_ACCESS_KEY_ID or not settings.AWS_SECRET_ACCESS_KEY:
        # Локальное хранение для разработки
        local_path = f"media/{s3_key}"
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        
        import shutil
        shutil.copy(file_path, local_path)
        return f"/media/{s3_key}"
    
    # Реальное S3 хранилище
    try:
        s3_client = boto3.client(
            's3',
            endpoint_url=settings.S3_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        
        s3_client.upload_file(file_path, settings.S3_BUCKET_NAME, s3_key)
        
        # Генерация публичного URL
        url = f"{settings.S3_ENDPOINT_URL}/{settings.S3_BUCKET_NAME}/{s3_key}"
        return url
    except ClientError as e:
        raise Exception(f"Failed to upload file to S3: {str(e)}")


def delete_from_s3(s3_key: str) -> bool:
    """
    Удаление файла из S3
    """
    if not settings.AWS_ACCESS_KEY_ID or not settings.AWS_SECRET_ACCESS_KEY:
        # Локальное удаление
        local_path = f"media/{s3_key}"
        if os.path.exists(local_path):
            os.remove(local_path)
        return True
    
    try:
        s3_client = boto3.client(
            's3',
            endpoint_url=settings.S3_ENDPOINT_URL,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        
        s3_client.delete_object(Bucket=settings.S3_BUCKET_NAME, Key=s3_key)
        return True
    except ClientError as e:
        raise Exception(f"Failed to delete file from S3: {str(e)}")

