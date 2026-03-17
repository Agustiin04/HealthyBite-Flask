from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app import db
from app.models import Order, Dish
from datetime import datetime, timedelta

kitchen_bp = Blueprint('kitchen', __name__)

def cocinero_required(f):
    """Decorator para requerir rol de cocinero"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_cocinero():
            from flask import flash, redirect, url_for
            flash('Acceso denegado. Se requiere rol de cocinero.', 'error')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function

@kitchen_bp.route('/')
@login_required
@cocinero_required
def kitchen_dashboard():
    """Panel de cocina - gestión de pedidos (SOLO COCINEROS)"""
   
    orders = Order.query.filter(Order.status.in_(['pending', 'preparing', 'ready'])).order_by(Order.created_at.desc()).limit(50).all()
    
    
    last_24h = datetime.utcnow() - timedelta(hours=24)
    recent_orders = Order.query.filter(Order.created_at >= last_24h).count()
    completed_orders = Order.query.filter(
        Order.created_at >= last_24h, 
        Order.status == 'delivered'
    ).count()
    
    stats = {
        'total_orders': Order.query.count(),
        'pending_orders': Order.query.filter_by(status='pending').count(),
        'preparing_orders': Order.query.filter_by(status='preparing').count(),
        'ready_orders': Order.query.filter_by(status='ready').count(),
        'recent_orders_24h': recent_orders,
        'completed_orders_24h': completed_orders,
        'completion_rate': (completed_orders / recent_orders * 100) if recent_orders > 0 else 0
    }
    
    return render_template('kitchen.html', 
                         orders=orders, 
                         stats=stats,
                         user=current_user)

@kitchen_bp.route('/api/orders')
@login_required
@cocinero_required
def api_kitchen_orders():
    """API para obtener pedidos de cocina (SOLO COCINEROS)"""
    status_filter = request.args.get('status', '')
    
    query = Order.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    orders = query.order_by(Order.created_at.asc()).all()
    
    return jsonify([{
        'id': order.id,
        'user_name': order.user.name,
        'user_email': order.user.email,
        'total_amount': order.total_amount,
        'status': order.status,
        'created_at': order.created_at.isoformat(),
        'special_instructions': order.special_instructions,
        'status_badge': order.get_status_badge(),
        'status_text': order.get_status_text()
    } for order in orders])

@kitchen_bp.route('/api/order/<int:order_id>/update', methods=['POST'])
@login_required
@cocinero_required
def update_order_status(order_id):
    """Actualizar estado del pedido (SOLO COCINEROS)"""
    try:
        order = Order.query.get_or_404(order_id)
        new_status = request.json.get('status')
        
        valid_statuses = ['pending', 'preparing', 'ready', 'delivered']
        if new_status not in valid_statuses:
            return jsonify({
                'success': False, 
                'message': f'Estado inválido. Debe ser: {", ".join(valid_statuses)}'
            }), 400
        
        order.status = new_status
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': f'Estado del pedido #{order.id} actualizado a: {new_status}',
            'order': {
                'id': order.id,
                'status': order.status,
                'status_badge': order.get_status_badge(),
                'status_text': order.get_status_text()
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False, 
            'message': f'Error al actualizar pedido: {str(e)}'
        }), 500

@kitchen_bp.route('/api/stats')
@login_required
@cocinero_required
def api_kitchen_stats():
    """API para estadísticas de cocina (SOLO COCINEROS)"""
    from datetime import datetime, timedelta
    
    last_24h = datetime.utcnow() - timedelta(hours=24)
    
    recent_orders = Order.query.filter(Order.created_at >= last_24h).count()
    completed_orders = Order.query.filter(
        Order.created_at >= last_24h, 
        Order.status == 'delivered'
    ).count()
    
    return jsonify({
        'recent_orders_24h': recent_orders,
        'completed_orders_24h': completed_orders,
        'completion_rate': (completed_orders / recent_orders * 100) if recent_orders > 0 else 0
    })