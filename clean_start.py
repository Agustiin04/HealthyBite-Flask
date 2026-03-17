import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def init_database():
    """Reiniciar base de datos con datos de ejemplo y esquema actualizado"""
    from app import create_app, db
    from app.models import Dish, User
    
    app = create_app()
    
    with app.app_context():
        print("🔄 Reiniciando base de datos con esquema actualizado...")
        
       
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
                'preparation_time': 15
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
                'preparation_time': 10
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
                'preparation_time': 20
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
                'preparation_time': 8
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
                'preparation_time': 18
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
                'preparation_time': 12
            }
        ]
        
        
        for dish_data in sample_dishes:
            dish = Dish(**dish_data)
            db.session.add(dish)
        
    
        example_user = User(
            email="usuario@ejemplo.com",
            name="Usuario Demo",
            role="cliente",  
            loyalty_points=750,
            total_orders=8,
            total_spent=120.50
        )
        example_user.update_membership()
        db.session.add(example_user)
        
        
        example_chef = User(
            email="cocinero@healthybite.com",
            name="Chef Master",
            role="cocinero",  
            loyalty_points=1200,
            total_orders=15,
            total_spent=250.75
        )
        example_chef.update_membership()
        db.session.add(example_chef)
        
        db.session.commit()
        print(f"✅ {len(sample_dishes)} platos insertados en la base de datos")
        print("✅ Usuario de ejemplo creado (usuario@ejemplo.com)")
        print("✅ Cocinero de ejemplo creado (cocinero@healthybite.com)")
        print("🎯 Base de datos inicializada correctamente")
        print("\n🔑 Credenciales de prueba:")
        print("   • Cliente: usuario@ejemplo.com / Cualquier nombre")
        print("   • Cocinero: cocinero@healthybite.com / Cualquier nombre")
        print("   • Google OAuth: Disponible si está configurado")

if __name__ == '__main__':
    init_database()