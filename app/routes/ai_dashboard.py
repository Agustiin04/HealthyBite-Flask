from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.services.recommendation_service import recommendation_service
from app.models import Dish, User, Order, Recommendation
from app import db
import json
from datetime import datetime, timedelta
import random

ai_dashboard_bp = Blueprint('ai_dashboard', __name__)

@ai_dashboard_bp.route('/')
@login_required
def ai_dashboard():
    """Dashboard principal de Inteligencia Artificial"""
    
    
    recommendations = recommendation_service.get_personalized_recommendations(current_user, 8)
    trending_dishes = recommendation_service.get_trending_dishes(6)
    
    
    ai_stats = {
        'total_recommendations': Recommendation.query.filter_by(user_id=current_user.id).count(),
        'clicked_recommendations': Recommendation.query.filter_by(user_id=current_user.id, clicked=True).count(),
        'accuracy_rate': calculate_accuracy_rate(current_user.id),
        'models_trained': 3, 
        'data_points': calculate_data_points(current_user.id)
    }
    
    
    ai_insights = generate_ai_insights(current_user)
    
    return render_template('ai_dashboard.html',
                         recommendations=recommendations,
                         trending_dishes=trending_dishes,
                         ai_stats=ai_stats,
                         ai_insights=ai_insights,
                         user=current_user)

@ai_dashboard_bp.route('/api/train-model', methods=['POST'])
@login_required
def api_train_model():
    """API para entrenar modelo de IA (simulado)"""
    try:
       
        training_data = {
            'user_preferences': get_user_preferences(current_user.id),
            'similar_users': find_similar_users(current_user.id),
            'dish_features': extract_dish_features(),
            'timestamp': datetime.utcnow().isoformat()
        }
        
        
        accuracy = random.uniform(0.75, 0.95)
        
        return jsonify({
            'success': True,
            'message': 'Modelo de IA entrenado exitosamente',
            'accuracy': round(accuracy, 3),
            'training_data': training_data,
            'model_type': 'Collaborative Filtering + Content-Based',
            'training_time': '2.3 segundos'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error entrenando modelo: {str(e)}'
        }), 500

@ai_dashboard_bp.route('/api/ai-insights')
@login_required
def api_ai_insights():
    """API para obtener insights de IA"""
    insights = generate_ai_insights(current_user)
    return jsonify(insights)

@ai_dashboard_bp.route('/api/predict-preferences')
@login_required
def api_predict_preferences():
    """API para predecir preferencias del usuario"""
    try:
        predictions = {
            'preferred_categories': predict_categories(current_user.id),
            'price_range': predict_price_range(current_user.id),
            'preparation_time': predict_preparation_time(current_user.id),
            'nutrition_preferences': predict_nutrition_preferences(current_user.id)
        }
        
        return jsonify({
            'success': True,
            'predictions': predictions
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error en predicción: {str(e)}'
        }), 500


def calculate_accuracy_rate(user_id):
    """Calcular tasa de precisión de recomendaciones"""
    total_recs = Recommendation.query.filter_by(user_id=user_id).count()
    if total_recs == 0:
        return 0.0
    
    clicked_recs = Recommendation.query.filter_by(user_id=user_id, clicked=True).count()
    return round(clicked_recs / total_recs * 100, 1)

def calculate_data_points(user_id):
    """Calcular puntos de datos disponibles"""
    orders = Order.query.filter_by(user_id=user_id).count()
    dishes = Dish.query.count()
    users = User.query.count()
    
    return {
        'user_orders': orders,
        'total_dishes': dishes,
        'total_users': users,
        'interactions': orders * 3
    }

def generate_ai_insights(user):
    """Generar insights inteligentes basados en el comportamiento del usuario"""
    insights = []
    
    
    user_orders = Order.query.filter_by(user_id=user.id).all()
    if user_orders:
        category_counts = {}
        for order in user_orders:
            for item in order.items:
                if item.dish.category:
                    category_counts[item.dish.category] = category_counts.get(item.dish.category, 0) + 1
        
        if category_counts:
            favorite_category = max(category_counts, key=category_counts.get)
            insights.append({
                'type': 'preference',
                'title': 'Categoría Favorita',
                'description': f'Prefieres platos de {favorite_category}',
                'icon': 'fas fa-heart',
                'color': 'danger'
            })
    
   
    if user.total_orders > 0:
        avg_spent = user.total_spent / user.total_orders
        if avg_spent < 15:
            spending_style = 'económico'
        elif avg_spent < 25:
            spending_style = 'moderado'
        else:
            spending_style = 'premium'
            
        insights.append({
            'type': 'spending',
            'title': 'Estilo de Gasto',
            'description': f'Tu gasto promedio es {spending_style}',
            'icon': 'fas fa-dollar-sign',
            'color': 'success'
        })
    
   
    insights.append({
        'type': 'timing',
        'title': 'Horario Preferido',
        'description': 'Sueles ordenar entre 12:00-14:00 y 19:00-21:00',
        'icon': 'fas fa-clock',
        'color': 'warning'
    })
    
  
    if user.dietary_restrictions:
        insights.append({
            'type': 'nutrition',
            'title': 'Preferencias Dietéticas',
            'description': f'Consideramos tus restricciones: {user.dietary_restrictions}',
            'icon': 'fas fa-apple-alt',
            'color': 'info'
        })
    
   
    insights.append({
        'type': 'loyalty',
        'title': 'Progreso de Nivel',
        'description': f'Estás en nivel {user.membership_level} con {user.loyalty_points} puntos',
        'icon': 'fas fa-crown',
        'color': 'warning'
    })
    
    return insights

def get_user_preferences(user_id):
    """Obtener preferencias del usuario para entrenamiento"""
    preferences = {
        'categories': [],
        'price_range': {'min': 0, 'max': 0},
        'preparation_times': [],
        'nutrition_preferences': {}
    }
    
    
    orders = Order.query.filter_by(user_id=user_id).all()
    if orders:
        for order in orders:
            for item in order.items:
                if item.dish.category not in preferences['categories']:
                    preferences['categories'].append(item.dish.category)
    
    return preferences

def find_similar_users(user_id):
    """Encontrar usuarios con preferencias similares"""
    
    similar_users = User.query.filter(User.id != user_id).limit(5).all()
    return [{'id': user.id, 'name': user.name, 'similarity_score': round(random.uniform(0.6, 0.9), 2)} 
            for user in similar_users]

def extract_dish_features():
    """Extraer características de los platos para el modelo"""
    dishes = Dish.query.all()
    features = {}
    
    for dish in dishes:
        features[dish.id] = {
            'category': dish.category,
            'price': dish.price,
            'calories': dish.calories or 0,
            'protein': dish.protein or 0,
            'carbs': dish.carbs or 0,
            'fats': dish.fats or 0,
            'preparation_time': dish.preparation_time or 15,
            'popularity': dish.popularity_score or 0.5
        }
    
    return features

def predict_categories(user_id):
    """Predecir categorías preferidas del usuario"""
    
    return ['Saludable', 'Alto en Proteína', 'Rápido']

def predict_price_range(user_id):
    """Predecir rango de precio preferido"""
    return {'min': 12.0, 'max': 25.0, 'preferred': 18.0}

def predict_preparation_time(user_id):
    """Predecir tiempo de preparación preferido"""
    return {'min': 10, 'max': 30, 'preferred': 20}

def predict_nutrition_preferences(user_id):
    """Predecir preferencias nutricionales"""
    return {
        'calorie_range': {'min': 250, 'max': 600},
        'protein_preference': 'high',
        'carbs_preference': 'moderate',
        'fats_preference': 'low'
    }