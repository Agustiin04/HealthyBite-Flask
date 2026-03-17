import boto3
import os
from flask import current_app
import uuid
from botocore.exceptions import ClientError, NoCredentialsError

class S3Service:
    def __init__(self):
        self.s3_client = None
        self.bucket_name = None
        self.is_configured = False
        
    def init_s3(self, app):
        """Inicializar cliente S3 con configuración de la app"""
        try:
            
            self.bucket_name = os.environ.get('S3_BUCKET_NAME', 'healthybite-images-dev')
            aws_access_key = os.environ.get('AWS_ACCESS_KEY_ID')
            aws_secret_key = os.environ.get('AWS_SECRET_ACCESS_KEY')
            region = os.environ.get('AWS_REGION', 'us-east-1')
            
           
            if aws_access_key and aws_secret_key:
                self.s3_client = boto3.client(
                    's3',
                    aws_access_key_id=aws_access_key,
                    aws_secret_access_key=aws_secret_key,
                    region_name=region
                )
                
                
                try:
                    self.s3_client.head_bucket(Bucket=self.bucket_name)
                    self.is_configured = True
                    print(f"✅ S3 Service: Conectado a AWS S3 - Bucket: {self.bucket_name}")
                except ClientError as e:
                    error_code = e.response['Error']['Code']
                    if error_code == '404':
                        print(f"❌ Bucket {self.bucket_name} no encontrado")
                    elif error_code == '403':
                        print(f"❌ Acceso denegado al bucket {self.bucket_name}")
                    else:
                        print(f"❌ Error con bucket S3: {e}")
                    self.s3_client = None
            else:
                
                self.s3_client = None
                print("ℹ️  S3 Service: Modo desarrollo - Usando imágenes placeholder")
            
            return self.is_configured
            
        except NoCredentialsError:
            print("❌ S3 Service: No se encontraron credenciales AWS")
            self.s3_client = None
            return False
        except Exception as e:
            print(f"❌ Error inicializando S3: {e}")
            self.s3_client = None
            return False
    
    def upload_image(self, image_file, folder='dishes'):
        """Subir imagen a S3 y retornar URL"""
        try:
            if not self.s3_client or not self.is_configured:
                return self._get_placeholder_url()
            
            
            allowed_extensions = {'jpg', 'jpeg', 'png', 'gif', 'webp'}
            file_extension = image_file.filename.split('.')[-1].lower() if '.' in image_file.filename else 'jpg'
            
            if file_extension not in allowed_extensions:
                raise ValueError(f"Tipo de archivo no permitido: {file_extension}")
            
            
            filename = f"{folder}/{uuid.uuid4()}.{file_extension}"
            
            
            self.s3_client.upload_fileobj(
                image_file,
                self.bucket_name,
                filename,
                ExtraArgs={
                    'ACL': 'public-read',
                    'ContentType': f'image/{file_extension}',
                    'CacheControl': 'max-age=31536000'  
                }
            )
            
            
            image_url = f"https://{self.bucket_name}.s3.amazonaws.com/{filename}"
            print(f"✅ Imagen subida a S3: {image_url}")
            return image_url
            
        except ClientError as e:
            print(f"❌ Error AWS S3 al subir imagen: {e}")
            return self._get_placeholder_url()
        except Exception as e:
            print(f"❌ Error subiendo imagen a S3: {e}")
            return self._get_placeholder_url()
    
    def upload_dish_image(self, image_file, dish_id):
        """Subir imagen específica para un plato"""
        return self.upload_image(image_file, folder=f"dishes/{dish_id}")
    
    def upload_user_avatar(self, image_file, user_id):
        """Subir avatar de usuario"""
        return self.upload_image(image_file, folder=f"avatars/{user_id}")
    
    def delete_image(self, image_url):
        """Eliminar imagen de S3"""
        try:
            if not self.s3_client or not self.is_configured or 's3.amazonaws.com' not in image_url:
                return True
            
           
            key = image_url.split('.s3.amazonaws.com/')[-1]
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
            print(f"✅ Imagen eliminada de S3: {key}")
            return True
            
        except ClientError as e:
            print(f"❌ Error AWS S3 al eliminar imagen: {e}")
            return False
        except Exception as e:
            print(f"❌ Error eliminando imagen de S3: {e}")
            return False
    
    def list_images(self, folder=''):
        """Listar imágenes en un folder (para debugging)"""
        try:
            if not self.s3_client or not self.is_configured:
                return []
            
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=folder
            )
            
            return [obj['Key'] for obj in response.get('Contents', [])]
        except Exception as e:
            print(f"Error listando imágenes: {e}")
            return []
    
    def _get_placeholder_url(self):
        """Obtener URL de imagen placeholder"""
        import random
        placeholders = [
            'https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1467003909585-2f8a72700288?w=400&h=300&fit=crop',
            'https://images.unsplash.com/photo-1490645935967-10de6ba17061?w=400&h=300&fit=crop'
        ]
        return random.choice(placeholders)
    
    def get_service_status(self):
        """Obtener estado del servicio S3"""
        return {
            'configured': self.is_configured,
            'bucket_name': self.bucket_name,
            'client_available': self.s3_client is not None
        }

s3_service = S3Service()