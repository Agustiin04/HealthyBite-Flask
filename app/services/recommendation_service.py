# from app.models import Dish, User, Order, Review, Recommendation, OrderItem, db #
from datetime import datetime, timedelta
import random
import json
from app import db
from app.models import Dish, User, Order, Review, Recommendation, OrderItem
from app import db

class AdvancedRecommendationService:
    def __init__(self):
        self.categories = ['Saludable', 'Vegano', 'Alto en Proteína', 'Rápido', 'Bajo en Carbohidratos', 'Sin Gluten', 'Keto']
        self.accuracy_threshold = 0.85
        
    def get_personalized_recommendations(self, user, limit=8):
        """Sistema de recomendaciones con algoritmos simples pero efectivos"""
        try:
            recommendations = []

        
            history_based = self._get_history_based_recommendations(user, limit//2)
            recommendations.extend(history_based)

           
            dietary_based = self._get_dietary_based_recommendations(user, limit//4)
            recommendations.extend(dietary_based)
            
            
            popularity_based = self._get_popularity_based_recommendations(limit//4)
            recommendations.extend(popularity_based)

            
            content_based = self._get_simple_content_based(user, limit//4)
            recommendations.extend(content_based)
            
            
            seen_ids = set()
            unique_recommendations = []
            
            for rec in recommendations:
                if rec.id not in seen_ids and len(unique_recommendations) < limit:
                    seen_ids.add(rec.id)
                    unique_recommendations.append(rec)
            
            
            if len(unique_recommendations) < limit:
                additional = self._get_popularity_based_recommendations(limit - len(unique_recommendations))
                for rec in additional:
                    if rec.id not in seen_ids:
                        unique_recommendations.append(rec)
                        seen_ids.add(rec.id)
            
            self._save_recommendations(user, unique_recommendations)
            
            print(f"🎯 IA Simple: Generadas {len(unique_recommendations)} recomendaciones para {user.name}")
            return unique_recommendations
            
        except Exception as e:
            print(f"❌ Error en recomendaciones: {e}")
            return self._get_fallback_recommendations(limit)
    
    def _get_history_based_recommendations(self, user, limit):
        """Recomendaciones basadas en el historial del usuario"""
        if not user or user.total_orders == 0:
            return []

        recent_orders = Order.query.filter_by(user_id=user.id)\
                                 .order_by(Order.created_at.desc())\
                                 .limit(5).all()
        
        if not recent_orders:
            return []

        ordered_categories = set()
        for order in recent_orders:
            for item in order.items:
                if item.dish:
                    ordered_categories.add(item.dish.category)

        similar_dishes = Dish.query.filter(
            Dish.category.in_(list(ordered_categories)),
            Dish.is_available == True
        ).limit(limit).all()
        
        return similar_dishes
    
    def _get_dietary_based_recommendations(self, user, limit):
        """Recomendaciones basadas en restricciones dietéticas"""
        if not user or not user.dietary_restrictions:
            return []
        
        restrictions = user.dietary_restrictions.lower()
        query = Dish.query.filter_by(is_available=True)

        if 'vegano' in restrictions:
            query = query.filter_by(category='Vegano')
        elif 'vegetariano' in restrictions:
            query = query.filter(Dish.category.in_(['Vegano', 'Vegetariano']))
        elif 'sin gluten' in restrictions:
            query = query.filter(Dish.tags.contains('sin-gluten'))
        elif 'keto' in restrictions or 'bajo carbohidratos' in restrictions:
            query = query.filter_by(category='Bajo en Carbohidratos')
        elif 'alto proteína' in restrictions:
            query = query.filter_by(category='Alto en Proteína')
        
        return query.limit(limit).all()
    
    def _get_popularity_based_recommendations(self, limit):
        """Recomendaciones basadas en popularidad general"""
        return Dish.query.filter_by(is_available=True)\
                       .order_by(Dish.popularity_score.desc())\
                       .limit(limit).all()
    
    def _get_simple_content_based(self, user, limit):
        """Algoritmo simple de similitud de contenido"""
        try:
            user_preferences = self._get_user_preferences(user)
            
            if not user_preferences:
                return []
            
            all_dishes = Dish.query.filter_by(is_available=True).all()
            scored_dishes = []
            
            for dish in all_dishes:
                if dish.id in user_preferences:
                    continue
                    
                score = self._calculate_similarity_score(dish, user_preferences)
                scored_dishes.append((dish, score))
            
            scored_dishes.sort(key=lambda x: x[1], reverse=True)
            return [dish for dish, score in scored_dishes[:limit]]
            
        except Exception as e:
            print(f"Error en contenido basado simple: {e}")
            return []
    
    def _get_user_preferences(self, user):
        """Obtener preferencias del usuario"""
        preferences = set()
        
        recent_orders = Order.query.filter_by(user_id=user.id)\
                                 .order_by(Order.created_at.desc())\
                                 .limit(10).all()
        
        for order in recent_orders:
            for item in order.items:
                preferences.add(item.dish_id)
        
        positive_reviews = Review.query.filter_by(user_id=user.id, rating__gte=4).all()
        for review in positive_reviews:
            preferences.add(review.dish_id)
        
        return list(preferences)
    
    def _calculate_similarity_score(self, dish, user_preferences):
        """Calcular score de similitud simple"""
        score = 0.0
        
        liked_dishes = Dish.query.filter(Dish.id.in_(user_preferences)).all()
        
        for liked_dish in liked_dishes:
            if dish.category == liked_dish.category:
                score += 0.3
            
            if dish.price and liked_dish.price:
                price_ratio = min(dish.price, liked_dish.price) / max(dish.price, liked_dish.price)
                if price_ratio > 0.8:
                    score += 0.2
            
            if dish.calories and liked_dish.calories:
                calorie_ratio = min(dish.calories, liked_dish.calories) / max(dish.calories, liked_dish.calories)
                if calorie_ratio > 0.75:
                    score += 0.2
            
            score += (dish.popularity_score or 0) * 0.3
        
        return score
    
    def _get_collaborative_recommendations(self, user, limit):
        """Recomendaciones colaborativas simples - VERSIÓN SEGURA"""
        try:
            
            similar_users = self._find_similar_users(user)
            
            if not similar_users:
                return []
            
            
            dish_counts = {}
            
            
            orders = Order.query.filter(Order.user_id.in_(similar_users)).all()
            for order in orders:
                for item in order.items:
                    dish_id = item.dish_id
                    dish_counts[dish_id] = dish_counts.get(dish_id, 0) + 1
            
            
            sorted_dish_ids = sorted(dish_counts.keys(), 
                                   key=lambda x: dish_counts[x], 
                                   reverse=True)[:limit*2]
            
            if not sorted_dish_ids:
                return []
                
            return Dish.query.filter(Dish.id.in_(sorted_dish_ids)).all()
            
        except Exception as e:
            print(f"Error en recomendaciones colaborativas: {e}")
            return []
    
    def _find_similar_users(self, user):
        """Encontrar usuarios con preferencias similares"""
        user_preferences = self._get_user_preferences(user)
        
        if not user_preferences:
            return []
        
        
        similar_users = set()
        
        for dish_id in user_preferences:
            
            orders_with_dish = Order.query.join(Order.items).filter(
                OrderItem.dish_id == dish_id
            ).all()
            
            for order in orders_with_dish:
                if order.user_id != user.id:
                    similar_users.add(order.user_id)
        
        return list(similar_users)
    
    def _get_fallback_recommendations(self, limit):
        """Recomendaciones de respaldo"""
        return Dish.query.filter_by(is_available=True)\
                       .order_by(Dish.popularity_score.desc())\
                       .limit(limit).all()
    
    def _save_recommendations(self, user, recommendations):
        """Guardar recomendaciones en la base de datos"""
        try:
            for i, dish in enumerate(recommendations):
                score = 1.0 - (i * 0.1)
                reason = self._generate_recommendation_reason(dish, user)
                
                rec = Recommendation(
                    user_id=user.id,
                    dish_id=dish.id,
                    score=score,
                    reason=reason,
                    algorithm_used="simple_ai"
                )
                db.session.add(rec)
            
            db.session.commit()
        except Exception as e:
            print(f"Error guardando recomendaciones: {e}")
            db.session.rollback()
    
    def _generate_recommendation_reason(self, dish, user):
        """Generar razón para la recomendación"""
        reasons = []
        
        if user.dietary_restrictions and 'vegano' in user.dietary_restrictions.lower() and dish.category == 'Vegano':
            reasons.append("Perfecto para tu dieta vegana")
        
        if dish.calories and dish.calories < 400:
            reasons.append("Opción baja en calorías")
        
        if dish.protein and dish.protein > 25:
            reasons.append("Alto contenido proteico")
        
        if dish.popularity_score > 0.8:
            reasons.append("Muy popular entre nuestros usuarios")
        
       
        user_preferences = self._get_user_preferences(user)
        if user_preferences:
            reasons.append("Similar a tus elecciones anteriores")
        
        return ", ".join(reasons) if reasons else "Recomendación personalizada"
    
    def get_dishes_by_category(self, category):
        return Dish.query.filter_by(category=category, is_available=True).all()
    
    def get_trending_dishes(self, limit=6):
        """Obtener platos trending"""
       
        recent_orders = Order.query.filter(
            Order.created_at >= datetime.utcnow() - timedelta(hours=24)
        ).all()
        
        if recent_orders:
            trending_dish_ids = set()
            for order in recent_orders:
                for item in order.items:
                    trending_dish_ids.add(item.dish_id)
            
            trending_dishes = Dish.query.filter(
                Dish.id.in_(list(trending_dish_ids))
            ).limit(limit).all()
            
            if trending_dishes:
                return trending_dishes
        
        return Dish.query.filter_by(is_available=True)\
                       .order_by(Dish.popularity_score.desc())\
                       .limit(limit).all()
    
    def log_recommendation_interaction(self, dish_id, clicked=True):
        """Registrar interacción con recomendación - VERSIÓN CORREGIDA"""
        try:
            
            recent_rec = Recommendation.query.filter_by(
                dish_id=dish_id
            ).order_by(Recommendation.created_at.desc()).first()
            
            if recent_rec:
                recent_rec.shown_to_user = True
                recent_rec.clicked = clicked
                recent_rec.interaction_time = datetime.utcnow()
                db.session.commit()
                
                if clicked:
                    print(f"📊 IA: Interacción registrada para plato {dish_id}")
            else:
                
                rec = Recommendation(
                    dish_id=dish_id,
                    shown_to_user=True,
                    clicked=clicked,
                    interaction_time=datetime.utcnow(),
                    algorithm_used="simple_ai"
                )
                db.session.add(rec)
                db.session.commit()
                
        except Exception as e:
            print(f"Error registrando interacción: {e}")
            db.session.rollback()


recommendation_service = AdvancedRecommendationService()