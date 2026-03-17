import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def init_database():
    
    from app import create_app, db
    from app.models import Dish, User
    
    app = create_app()
    
    with app.app_context():
        print("🔄 Reiniciando base de datos...")
        
        
        db.drop_all()
        db.create_all()
        print("✅ Base de datos recreada exitosamente")
        
        
        sample_dishes = [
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
            }
        ]
        
        
        for dish_data in sample_dishes:
            dish = Dish(**dish_data)
            db.session.add(dish)
        
        
        example_user = User(
            email="usuario@ejemplo.com",
            name="Usuario Demo",
            loyalty_points=350,
            total_orders=5,
            total_spent=75.50
        )
        example_user.update_membership()
        db.session.add(example_user)
        
        db.session.commit()
        print(f"✅ {len(sample_dishes)} platos insertados en la base de datos")
        print("✅ Usuario de ejemplo creado")
        print("🎯 Base de datos inicializada correctamente")
        print("🔑 Puedes iniciar sesión con cualquier email y nombre")
        print("📧 Ejemplo: usuario@ejemplo.com / Cualquier nombre")

if __name__ == '__main__':
    init_database()