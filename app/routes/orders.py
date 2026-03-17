from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app import db
from app.models import Order, OrderItem, Dish

orders_bp = Blueprint('orders', __name__)

@orders_bp.route('/my-orders')
@login_required
def my_orders():
    """Página de mis pedidos (para clientes)"""
    
    user_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    
    
    stats = {
        'total_orders': len(user_orders),
        'pending_orders': len([o for o in user_orders if o.status in ['pending', 'preparing']]),
        'delivered_orders': len([o for o in user_orders if o.status == 'delivered']),
        'total_spent': sum(order.total_amount for order in user_orders) if user_orders else 0
    }
    
    return render_template('my_orders.html', 
                         orders=user_orders, 
                         stats=stats,
                         user=current_user)

@orders_bp.route('/api/my-orders')
@login_required
def api_my_orders():
    """API para obtener los pedidos del usuario actual"""
    status_filter = request.args.get('status', '')
    
    query = Order.query.filter_by(user_id=current_user.id)
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    orders = query.order_by(Order.created_at.desc()).all()
    
    return jsonify([{
        'id': order.id,
        'total_amount': order.total_amount,
        'status': order.status,
        'created_at': order.created_at.strftime('%d/%m/%Y %H:%M'),
        'estimated_delivery': order.estimated_delivery.strftime('%d/%m/%Y %H:%M') if order.estimated_delivery else '',
        'tracking_code': order.tracking_code,
        'special_instructions': order.special_instructions,
        'status_badge': order.get_status_badge(),
        'status_text': order.get_status_text(),
        'items_count': len(order.items)
    } for order in orders])

@orders_bp.route('/order/<int:order_id>/details')
@login_required
def order_details(order_id):
    """Detalles de un pedido específico"""
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    
    return render_template('order_details.html', 
                         order=order,
                         user=current_user)

@orders_bp.route('/api/order/<int:order_id>/details')
@login_required
def api_order_details(order_id):
    """API para detalles de un pedido"""
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    
    order_data = {
        'id': order.id,
        'total_amount': order.total_amount,
        'status': order.status,
        'created_at': order.created_at.strftime('%d/%m/%Y %H:%M'),
        'estimated_delivery': order.estimated_delivery.strftime('%d/%m/%Y %H:%M') if order.estimated_delivery else 'No estimado',
        'tracking_code': order.tracking_code,
        'special_instructions': order.special_instructions,
        'status_badge': order.get_status_badge(),
        'status_text': order.get_status_text(),
        'items': []
    }
    
    for item in order.items:
        order_data['items'].append({
            'dish_name': item.dish.name,
            'quantity': item.quantity,
            'unit_price': item.unit_price,
            'total_price': item.quantity * item.unit_price,
            'special_instructions': item.special_instructions
        })
    
    return jsonify(order_data)

@orders_bp.route('/api/order/<int:order_id>/track')
@login_required
def api_order_track(order_id):
    """API para tracking de pedido"""
    order = Order.query.filter_by(id=order_id, user_id=current_user.id).first_or_404()
    
    
    location_mapping = {
        'pending': 'Restaurante - Esperando confirmación',
        'preparing': 'Cocina - En preparación',
        'ready': 'Restaurante - Listo para entrega',
        'in_delivery': 'En camino - Repartidor asignado',
        'delivered': 'Entregado - Pedido completado'
    }
    
    tracking_info = {
        'current_status': order.status,
        'current_location': location_mapping.get(order.status, 'Desconocido'),
        'estimated_delivery': order.estimated_delivery.strftime('%H:%M') if order.estimated_delivery else '',
        'progress_percentage': {
            'pending': 10,
            'preparing': 40,
            'ready': 70,
            'in_delivery': 90,
            'delivered': 100
        }.get(order.status, 0)
    }
    
    return jsonify(tracking_info)