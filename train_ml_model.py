import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def train_ml_model():
    """Script para entrenar el modelo de IA"""
    from app import create_app
    from app.services.recommendation_service import recommendation_service
    
    app = create_app()
    
    with app.app_context():
        print("🧠 Entrenando modelo de IA...")
        
     
        features = recommendation_service._prepare_training_data()
        
        if len(features) >= 2:
            similarity_matrix = recommendation_service._train_content_based_model(features)
            print(f"✅ Modelo entrenado con {len(features)} platos")
            print(f"📊 Matriz de similitud: {similarity_matrix.shape}")
        else:
            print("❌ No hay suficientes datos para entrenar el modelo")
        
        print("🎯 Entrenamiento completado")

if __name__ == '__main__':
    train_ml_model()