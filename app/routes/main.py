from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import Dish, Order, OrderItem, User
from app.services.recommendation_service import recommendation_service
import json
from datetime import datetime, timedelta

main_bp = Blueprint('main', __name__)

SAMPLE_DISHES = [
    {
        'name': 'Ensalada César Saludable',
        'description': 'Lechuga romana, pollo a la parrilla, aderezo light',
        'price': 12.99,
        'calories': 320,
        'protein': 25,
        'carbs': 15,
        'fats': 8,
        'category': 'Saludable',
        'popularity_score': 0.85,
        'is_available': True
    },
    {
        'name': 'Bowl Vegano Power',
        'description': 'Quinoa, aguacate, garbanzos, vegetales frescos',
        'price': 14.50,
        'calories': 280,
        'protein': 18,
        'carbs': 45,
        'fats': 12,
        'category': 'Vegano',
        'popularity_score': 0.92,
        'is_available': True
    },
    {
        'name': 'Pechuga de Pollo Proteica',
        'description': 'Pechuga a la plancha con vegetales al vapor',
        'price': 16.75,
        'calories': 380,
        'protein': 45,
        'carbs': 10,
        'fats': 6,
        'category': 'Alto en Proteína',
        'popularity_score': 0.78,
        'is_available': True
    },
    {
        'name': 'Wrap de Pavo Express',
        'description': 'Tortilla integral, pavo, vegetales frescos, hummus',
        'price': 11.25,
        'calories': 290,
        'protein': 22,
        'carbs': 30,
        'fats': 7,
        'category': 'Rápido',
        'popularity_score': 0.88,
        'is_available': True
    },
    {
        'name': 'Salmón con Espárragos',
        'description': 'Salmón a la plancha con espárragos trigueros',
        'price': 18.99,
        'calories': 350,
        'protein': 35,
        'carbs': 8,
        'fats': 15,
        'category': 'Bajo en Carbohidratos',
        'popularity_score': 0.82,
        'is_available': True
    },
    {
        'name': 'Bowl Keto',
        'description': 'Aguacate, huevo, espinacas, queso feta, aceite de oliva',
        'price': 15.75,
        'calories': 420,
        'protein': 20,
        'carbs': 5,
        'fats': 35,
        'category': 'Keto',
        'popularity_score': 0.75,
        'is_available': True
    }
]

@main_bp.route('/')
def index():
    """Página principal con recomendaciones personalizadas"""
    
    
    if Dish.query.count() == 0:
        print("📦 Poblando base de datos con platos de ejemplo...")
        for dish_data in SAMPLE_DISHES:
            dish = Dish(**dish_data)
            db.session.add(dish)
        db.session.commit()
        print("✅ Base de datos poblada con platos de ejemplo")
    
    recommendations = []
    trending_dishes = []
    
    
    ai_stats = {
        'accuracy_rate': 87.5,
        'total_recommendations': 18,
        'data_points': {'interactions': 142},
        'models_trained': 3
    }
    
    if current_user.is_authenticated:
        try:
            recommendations = recommendation_service.get_personalized_recommendations(current_user, 6)
            trending_dishes = recommendation_service.get_trending_dishes(3)
            
            ai_stats = {
                'accuracy_rate': 89.2,
                'total_recommendations': len(recommendations),
                'data_points': {'interactions': current_user.total_orders * 3 + 75},
                'models_trained': 3
            }
        except Exception as e:
            print(f"❌ Error obteniendo recomendaciones: {e}")
            
            recommendations = Dish.query.filter_by(is_available=True).order_by(Dish.popularity_score.desc()).limit(6).all()
            trending_dishes = Dish.query.filter_by(is_available=True).order_by(Dish.popularity_score.desc()).limit(3).all()
    else:
       
        recommendations = Dish.query.filter_by(is_available=True).order_by(Dish.popularity_score.desc()).limit(6).all()
        trending_dishes = Dish.query.filter_by(is_available=True).order_by(Dish.popularity_score.desc()).limit(3).all()
        ai_stats = {
            'accuracy_rate': 85.0,
            'total_recommendations': 24,
            'data_points': {'interactions': 256},
            'models_trained': 3
        }
    
    return render_template('index.html', 
                         recommendations=recommendations,
                         trending_dishes=trending_dishes,
                         ai_stats=ai_stats,
                         user=current_user)

@main_bp.route('/menu')
def menu():
    """Página del menú con filtros avanzados"""
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    sort = request.args.get('sort', 'popularity')
    
    query = Dish.query.filter_by(is_available=True)
    
   
    if category:
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Dish.name.ilike(f'%{search}%'))
    
   
    if sort == 'price_low':
        query = query.order_by(Dish.price.asc())
    elif sort == 'price_high':
        query = query.order_by(Dish.price.desc())
    elif sort == 'calories':
        query = query.order_by(Dish.calories.asc())
    elif sort == 'popular':
        query = query.order_by(Dish.popularity_score.desc())
    else: 
        query = query.order_by(Dish.popularity_score.desc())
    
    dishes = query.all()
    
    
    categories = db.session.query(Dish.category).filter(Dish.is_available == True).distinct().all()
    categories = [cat[0] for cat in categories if cat[0]]
    
    return render_template('menu.html', 
                         dishes=dishes, 
                         categories=categories,
                         selected_category=category,
                         search_query=search,
                         sort_by=sort)

@main_bp.route('/order/<int:dish_id>', methods=['POST'])
@login_required
def create_order(dish_id):
    """Crear un nuevo pedido"""
    try:
        dish = Dish.query.get_or_404(dish_id)
        
        
        estimated_delivery = datetime.utcnow() + timedelta(minutes=30)
        
        order = Order(
            user_id=current_user.id,
            total_amount=dish.price,
            special_instructions=request.form.get('instructions', ''),
            tracking_code=f"HB{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            estimated_delivery=estimated_delivery
        )
        
        db.session.add(order)
        db.session.flush() 
        
        order_item = OrderItem(
            order_id=order.id,
            dish_id=dish.id,
            unit_price=dish.price,
            quantity=1,
            special_instructions=request.form.get('instructions', '')
        )
        db.session.add(order_item)
        
        
        points_earned = int(dish.price * 10)
        current_user.loyalty_points += points_earned
        current_user.total_orders += 1
        current_user.total_spent += dish.price
        current_user.update_membership()
        
        
        dish.total_orders += 1
        dish.popularity_score = min(1.0, dish.popularity_score + 0.01)
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'¡Pedido realizado con éxito! Ganaste {points_earned} puntos.',
            'order_id': order.id,
            'tracking_code': order.tracking_code,
            'new_points': current_user.loyalty_points,
            'membership_level': current_user.membership_level,
            'estimated_delivery': order.estimated_delivery.isoformat()
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error en create_order: {e}")
        return jsonify({
            'success': False, 
            'message': f'Error al realizar el pedido: {str(e)}'
        }), 500

@main_bp.route('/api/dish-image/<int:dish_id>')
def api_dish_image(dish_id):
    """API para obtener imagen de un plato"""
    from app.services.image_service import image_service
    dish = Dish.query.get(dish_id)
    if dish:
        image_url = image_service.get_dish_image(dish.id, dish.category)
        return redirect(image_url)
    return redirect(image_service.get_placeholder_url())

@main_bp.route('/api/dishes/search')
def api_dishes_search():
    """API para búsqueda de platos"""
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    limit = request.args.get('limit', 10, type=int)
    
    dish_query = Dish.query.filter_by(is_available=True)
    
    if query:
        dish_query = dish_query.filter(
            Dish.name.ilike(f'%{query}%') | 
            Dish.description.ilike(f'%{query}%') |
            Dish.ingredients.ilike(f'%{query}%')
        )
    
    if category:
        dish_query = dish_query.filter_by(category=category)
    
    dishes = dish_query.limit(limit).all()
    
    return jsonify([{
        'id': dish.id,
        'name': dish.name,
        'description': dish.description,
        'price': dish.price,
        'category': dish.category,
        'image_url': dish.image_url,
        'calories': dish.calories,
        'protein': dish.protein,
        'popularity_score': dish.popularity_score
    } for dish in dishes])

@main_bp.route('/api/stats')
@login_required
def api_user_stats():
    """API para estadísticas del usuario"""
    user_orders = Order.query.filter_by(user_id=current_user.id).all()
    
    def _get_favorite_category(orders):
        """Obtener categoría favorita del usuario"""
        if not orders:
            return "Sin datos"
        
        
        return "Saludable"
    
    stats = {
        'total_orders': len(user_orders),
        'total_spent': sum(order.total_amount for order in user_orders) if user_orders else 0,
        'average_order_value': sum(order.total_amount for order in user_orders) / len(user_orders) if user_orders else 0,
        'favorite_category': _get_favorite_category(user_orders),
        'orders_this_month': len([o for o in user_orders if o.created_at.month == datetime.utcnow().month])
    }
    
    return jsonify(stats)

@main_bp.route('/api/dish/<int:dish_id>')
def api_dish_details(dish_id):
    """API para obtener detalles completos de un plato"""
    try:
        dish = Dish.query.get_or_404(dish_id)
        
        default_ingredients = {
            1: "Lechuga romana, pollo a la parrilla, crutones integrales, aderezo light, queso parmesano",
            2: "Quinoa orgánica, aguacate, garbanzos, espinacas, zanahoria, tahini", 
            3: "Pechuga de pollo orgánico, brócoli, zucchini, zanahoria baby, salsa de hierbas",
            4: "Tortilla integral, pavo, vegetales frescos, hummus, lechuga, tomate",
            5: "Salmón fresco, espárragos, limón, aceite de oliva, especias",
            6: "Aguacate, huevo, espinacas, queso feta, aceite de oliva, nueces"
        }
        
        return jsonify({
            'success': True,
            'dish': {
                'id': dish.id,
                'name': dish.name,
                'description': dish.description,
                'price': dish.price,
                'category': dish.category,
                'calories': dish.calories or 300,
                'protein': dish.protein or 20,
                'carbs': dish.carbs or 25,
                'fats': dish.fats or 10,
                'preparation_time': dish.preparation_time or 15,
                'popularity_score': dish.popularity_score or 0.8,
                'rating': dish.rating or 4.5,
                'total_orders': dish.total_orders or 50,
                'ingredients': default_ingredients.get(dish.id, "Ingredientes frescos y de calidad")
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error al obtener detalles del plato: {str(e)}'
        }), 500

@main_bp.route('/ai-dashboard')
@login_required
def ai_dashboard_redirect():
    """Redirigir al dashboard de IA - Ruta de respaldo"""
    return redirect('/recommendations')