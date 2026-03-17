from flask import request, session
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from flask_login import login_user
from app import db
from app.models import User
import secrets
import os
import json

class AuthService:
    def __init__(self):
        self.google_client_id = os.environ.get("GOOGLE_CLIENT_ID")
    
    def init_oauth(self, app):
        """Inicializar configuración de OAuth"""
        if self.google_client_id:
            print("✅ Google OAuth configurado correctamente")
            app.config['GOOGLE_CLIENT_ID'] = self.google_client_id
        else:
            print("ℹ️  Google OAuth no configurado - Usando autenticación tradicional")
        return self
    
    def get_google_oauth(self):
        return None
    
    def verify_google_token(self, token):
        """Verificar token de Google OAuth"""
        try:
            if not self.google_client_id:
                return None, "Google OAuth no configurado"
            
            
            idinfo = id_token.verify_oauth2_token(
                token, google_requests.Request(), self.google_client_id
            )
            
            
            if idinfo['aud'] != self.google_client_id:
                return None, "Token audience mismatch"
            
            return idinfo, "Token válido"
            
        except ValueError as e:
            return None, f"Token inválido: {str(e)}"
        except Exception as e:
            return None, f"Error verificando token: {str(e)}"
    
    def handle_google_login(self, token):
        """Manejar login con Google"""
        try:
           
            user_info, message = self.verify_google_token(token)
            if not user_info:
                return None, message
            
            
            user = User.query.filter_by(email=user_info['email']).first()
            
            if not user:
                
                user = User(
                    email=user_info['email'],
                    name=user_info.get('name', user_info['email'].split('@')[0]),
                    role='cliente', 
                    avatar_url=user_info.get('picture'),
                    loyalty_points=secrets.randbelow(200),
                    total_orders=secrets.randbelow(10),
                    total_spent=secrets.randbelow(200) + 50.0
                )
                user.update_membership()
                db.session.add(user)
                db.session.commit()
                print(f"✅ Nuevo usuario creado via Google: {user.email}")
            
            return user, "Login exitoso con Google"
            
        except Exception as e:
            print(f"❌ Error en login con Google: {e}")
            return None, f"Error en autenticación: {str(e)}"
    
    def handle_traditional_login(self, email, name, role='cliente'):
        """Manejar login tradicional"""
        try:
            user = User.query.filter_by(email=email).first()
            if not user:
                user = User(
                    email=email, 
                    name=name,
                    role=role,
                    loyalty_points=secrets.randbelow(200),
                    total_orders=secrets.randbelow(10),
                    total_spent=secrets.randbelow(200) + 50.0
                )
                user.update_membership()
                db.session.add(user)
                db.session.commit()
                message = f'¡Cuenta {role} creada exitosamente! Bienvenido a HealthyBite.'
                is_new = True
            else:
                if user.name != name:
                    user.name = name
                if user.role != role:
                    user.role = role
                db.session.commit()
                message = f'¡Bienvenido de nuevo, {name}! (Rol: {role})'
                is_new = False
            
            return user, message, is_new
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f'Error al iniciar sesión: {str(e)}')
    
    def is_valid_email(self, email):
        """Validar formato de email"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

auth_service = AuthService()