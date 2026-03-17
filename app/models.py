from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import json


db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='cliente')
    dietary_restrictions = db.Column(db.Text)
    avatar_url = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    
    loyalty_points = db.Column(db.Integer, default=0)
    membership_level = db.Column(db.String(20), default='Bronce')
    total_orders = db.Column(db.Integer, default=0)
    total_spent = db.Column(db.Float, default=0.0)
    
    
    favorite_categories = db.Column(db.Text)
    allergy_alerts = db.Column(db.Text)
    
    
    orders = db.relationship('Order', backref='user', lazy=True)
    reviews = db.relationship('Review', backref='user', lazy=True)
    
    def get_membership_info(self):
        levels = {
            'Bronce': {
                'min_points': 0, 
                'benefits': ['Acceso básico', 'Recomendaciones estándar'],
                'discount': 0,
                'color': '#cd7f32'
            },
            'Plata': {
                'min_points': 500, 
                'benefits': ['5% descuento', 'Soporte prioritario', 'Envíos express'],
                'discount': 5,
                'color': '#c0c0c0'
            },
            'Oro': {
                'min_points': 1500, 
                'benefits': ['10% descuento', 'Envío gratis', 'Acceso anticipado', 'Nutricionista virtual'],
                'discount': 10,
                'color': '#ffd700'
            }
        }
        return levels.get(self.membership_level, {})
    
    def update_membership(self):
        points = self.loyalty_points
        if points >= 1500:
            self.membership_level = 'Oro'
        elif points >= 500:
            self.membership_level = 'Plata'
        else:
            self.membership_level = 'Bronce'
    
    def is_cocinero(self):
        return self.role == 'cocinero'
    
    def is_cliente(self):
        return self.role == 'cliente'
    
    def get_favorite_categories(self):
        if self.favorite_categories:
            return json.loads(self.favorite_categories)
        return []
    
    def set_favorite_categories(self, categories):
        self.favorite_categories = json.dumps(categories)

class Dish(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float, nullable=False)
    calories = db.Column(db.Integer)
    protein = db.Column(db.Float)
    carbs = db.Column(db.Float)
    fats = db.Column(db.Float)
    category = db.Column(db.String(50))
    subcategory = db.Column(db.String(50)) 
    preparation_time = db.Column(db.Integer)
    difficulty = db.Column(db.String(20)) 
    image_url = db.Column(db.String(200), default='/static/images/placeholder-food.jpg')
    is_available = db.Column(db.Boolean, default=True)
    ingredients = db.Column(db.Text)
    tags = db.Column(db.Text)  
    
   
    popularity_score = db.Column(db.Float, default=0.0)
    rating = db.Column(db.Float, default=0.0)
    total_orders = db.Column(db.Integer, default=0)
    
    def get_tags(self):
        if self.tags:
            return json.loads(self.tags)
        return []
    
    def set_tags(self, tags_list):
        self.tags = json.dumps(tags_list)
    
    def __repr__(self):
        return f'<Dish {self.name}>'

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(50), default='pending')
    total_amount = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    estimated_delivery = db.Column(db.DateTime)
    special_instructions = db.Column(db.Text)
    delivery_address = db.Column(db.Text)
    
  
    tracking_code = db.Column(db.String(50), unique=True)
    current_location = db.Column(db.String(100))
    delivery_notes = db.Column(db.Text)
    
    
    items = db.relationship('OrderItem', backref='order', lazy=True)
    
    def get_status_badge(self):
        status_classes = {
            'pending': 'bg-warning',
            'confirmed': 'bg-info',
            'preparing': 'bg-primary',
            'ready': 'bg-success',
            'in_delivery': 'bg-info',
            'delivered': 'bg-secondary',
            'cancelled': 'bg-danger'
        }
        return status_classes.get(self.status, 'bg-secondary')
    
    def get_status_text(self):
        status_texts = {
            'pending': 'Pendiente',
            'confirmed': 'Confirmado',
            'preparing': 'En preparación',
            'ready': 'Listo para entrega',
            'in_delivery': 'En camino',
            'delivered': 'Entregado',
            'cancelled': 'Cancelado'
        }
        return status_texts.get(self.status, self.status)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    dish_id = db.Column(db.Integer, db.ForeignKey('dish.id'), nullable=False)
    quantity = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Float)
    special_instructions = db.Column(db.Text)
    

    dish = db.relationship('Dish', backref='order_items')

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    dish_id = db.Column(db.Integer, db.ForeignKey('dish.id'), nullable=False)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    rating = db.Column(db.Integer)  
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_verified = db.Column(db.Boolean, default=False)

class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    dish_id = db.Column(db.Integer, db.ForeignKey('dish.id'), nullable=False)
    score = db.Column(db.Float)  
    reason = db.Column(db.Text) 
    algorithm_used = db.Column(db.String(50), default='content_based')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    shown_to_user = db.Column(db.Boolean, default=False)
    clicked = db.Column(db.Boolean, default=False)
    interaction_time = db.Column(db.DateTime)
    
    user = db.relationship('User', backref=db.backref('recommendations', lazy=True))
    dish = db.relationship('Dish', backref=db.backref('recommendations', lazy=True))