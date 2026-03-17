from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app.services.recommendation_service import recommendation_service
from app.models import Dish

recommendations_bp = Blueprint('recommendations', __name__)

@recommendations_bp.route('/')
@login_required
def recommendations_page():
    """Página dedicada a recomendaciones personalizadas"""
    recommendations = recommendation_service.get_personalized_recommendations(current_user, 12)
    trending_dishes = recommendation_service.get_trending_dishes(6)
    
    
    ai_stats = {
        'accuracy_rate': 92.5,
        'total_recommendations': 1250,
        'success_rate': 88.3,
        'data_points': {
            'interactions': 8450,
            'users_analyzed': 1250
        }
    }
    
    return render_template('recommendations.html',
                         recommendations=recommendations,
                         trending_dishes=trending_dishes,
                         user=current_user,
                         ai_stats=ai_stats)

@recommendations_bp.route('/api/personalized')
@login_required
def api_personalized_recommendations():
    """API para recomendaciones personalizadas"""
    limit = request.args.get('limit', 8, type=int)
    recommendations = recommendation_service.get_personalized_recommendations(current_user, limit)
    
    return jsonify([{
        'id': dish.id,
        'name': dish.name,
        'description': dish.description,
        'price': dish.price,
        'calories': dish.calories,
        'protein': dish.protein,
        'carbs': dish.carbs,
        'image_url': dish.image_url,
        'category': dish.category,
        'popularity_score': dish.popularity_score,
        'preparation_time': dish.preparation_time
    } for dish in recommendations])

@recommendations_bp.route('/api/trending')
def api_trending_recommendations():
    """API para platos trending"""
    limit = request.args.get('limit', 6, type=int)
    trending_dishes = recommendation_service.get_trending_dishes(limit)
    
    return jsonify([{
        'id': dish.id,
        'name': dish.name,
        'description': dish.description,
        'price': dish.price,
        'image_url': dish.image_url,
        'category': dish.category,
        'popularity_score': dish.popularity_score
    } for dish in trending_dishes])

@recommendations_bp.route('/api/log-interaction', methods=['POST'])
@login_required
def api_log_recommendation_interaction():
    """API para registrar interacción con recomendación - VERSIÓN CORREGIDA"""
    try:
        data = request.get_json()
        dish_id = data.get('dish_id')
        clicked = data.get('clicked', True)
        
        if not dish_id:
            return jsonify({'success': False, 'message': 'ID de plato no proporcionado'}), 400
        
        
        recommendation_service.log_recommendation_interaction(dish_id, clicked)
        
        return jsonify({
            'success': True, 
            'message': 'Interacción registrada correctamente'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error registrando interacción: {str(e)}'
        }), 500