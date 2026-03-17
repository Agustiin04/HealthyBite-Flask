from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Order
from app.services.auth_service import auth_service
import secrets

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login con selección de rol"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
        
    if request.method == 'POST':
        
        if request.form.get('google_token'):
            return handle_google_login(request)
        else:
            return handle_traditional_login(request)
    
    return render_template('login.html')

def handle_google_login(request):
    """Manejar login con Google"""
    token = request.form.get('google_token')
    user, message = auth_service.handle_google_login(token)
    
    if user:
        login_user(user, remember=True)
        flash(f'¡Bienvenido con Google, {user.name}!', 'success')
        
        
        if user.is_cocinero():
            return redirect(url_for('kitchen.kitchen_dashboard'))
        else:
            return redirect(url_for('main.index'))
    else:
        flash(f'Error con Google Login: {message}', 'error')
        return render_template('login.html')

def handle_traditional_login(request):
    """Manejar login tradicional"""
    email = request.form.get('email', '').strip().lower()
    name = request.form.get('name', '').strip()
    role = request.form.get('role', 'cliente')
    
    if not email or not name:
        flash('Por favor completa todos los campos.', 'error')
        return render_template('login.html')
    
    if not auth_service.is_valid_email(email):
        flash('Por favor ingresa un email válido.', 'error')
        return render_template('login.html')
    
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
            
            if role == 'cocinero':
                flash(f'¡Cuenta de cocinero creada exitosamente! Bienvenido/a {name}.', 'success')
            else:
                flash(f'¡Cuenta creada exitosamente! Bienvenido/a {name}.', 'success')
        else:
            
            if user.name != name:
                user.name = name
            if user.role != role:
                user.role = role
                db.session.commit()
                flash(f'Rol actualizado a {role}. ¡Bienvenido de nuevo, {name}!', 'success')
            else:
                flash(f'¡Bienvenido de nuevo, {name}! (Rol: {role})', 'success')
        
        login_user(user, remember=True)
        
        
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        elif user.is_cocinero():
            return redirect(url_for('kitchen.kitchen_dashboard'))
        else:
            return redirect(url_for('main.index'))
        
    except Exception as e:
        db.session.rollback()
        flash('Error al iniciar sesión. Por favor intenta nuevamente.', 'error')
        print(f"Error en login: {e}")
        return render_template('login.html')

@auth_bp.route('/google/callback', methods=['POST'])
def google_callback():
    """API endpoint para Google OAuth callback"""
    if current_user.is_authenticated:
        return jsonify({'success': False, 'message': 'Ya estás autenticado'})
    
    token = request.json.get('token')
    if not token:
        return jsonify({'success': False, 'message': 'Token no proporcionado'})
    
    user, message = auth_service.handle_google_login(token)
    
    if user:
        login_user(user, remember=True)
        return jsonify({
            'success': True, 
            'message': f'¡Bienvenido {user.name}!',
            'user': {
                'name': user.name,
                'email': user.email,
                'role': user.role
            }
        })
    else:
        return jsonify({'success': False, 'message': message})

@auth_bp.route('/logout')
@login_required
def logout():
    """Cerrar sesión"""
    logout_user()
    flash('Has cerrado sesión exitosamente.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/profile')
@login_required
def profile():
    """Página de perfil del usuario"""
    user_orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).limit(10).all()
    
    return render_template('profile.html', 
                         user=current_user, 
                         orders=user_orders)

@auth_bp.route('/switch-role/<role>')
@login_required
def switch_role(role):
    """Cambiar rol de usuario"""
    if role not in ['cliente', 'cocinero']:
        flash('Rol inválido.', 'error')
        return redirect(url_for('auth.profile'))
    
    try:
        current_user.role = role
        db.session.commit()
        flash(f'Rol cambiado a {role} exitosamente.', 'success')
    except Exception as e:
        db.session.rollback()
        flash('Error al cambiar rol.', 'error')
    
    if role == 'cocinero':
        return redirect(url_for('kitchen.kitchen_dashboard'))
    else:
        return redirect(url_for('main.index'))

@auth_bp.route('/api/user/profile', methods=['GET'])
@login_required
def api_user_profile():
    """API para datos del perfil del usuario"""
    return jsonify({
        'id': current_user.id,
        'name': current_user.name,
        'email': current_user.email,
        'role': current_user.role,
        'loyalty_points': current_user.loyalty_points,
        'membership_level': current_user.membership_level,
        'total_orders': current_user.total_orders,
        'total_spent': current_user.total_spent,
        'dietary_restrictions': current_user.dietary_restrictions,
        'member_since': current_user.created_at.isoformat(),
        'membership_info': current_user.get_membership_info()
    })

@auth_bp.route('/api/user/update', methods=['POST'])
@login_required
def api_update_profile():
    """API para actualizar perfil del usuario"""
    try:
        data = request.get_json()
        
        if 'name' in data:
            current_user.name = data['name'].strip()
        
        if 'dietary_restrictions' in data:
            current_user.dietary_restrictions = data['dietary_restrictions'].strip()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Perfil actualizado correctamente',
            'user': {
                'name': current_user.name,
                'dietary_restrictions': current_user.dietary_restrictions
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Error al actualizar perfil: {str(e)}'
        }), 500