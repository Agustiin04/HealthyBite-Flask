from app import create_app
import os
from dotenv import load_dotenv


load_dotenv()

app = create_app()

def check_environment():
    """Verificar configuración del entorno"""
    print("🔍 Verificando configuración del entorno...")
    
    
    google_client_id = os.environ.get('GOOGLE_CLIENT_ID')
    google_client_secret = os.environ.get('GOOGLE_CLIENT_SECRET')
    
    if google_client_id and google_client_secret:
        print("✅ Google OAuth configurado")
    else:
        print("⚠️  Google OAuth no configurado - Usando autenticación tradicional")
    
    
    aws_access_key = os.environ.get('AWS_ACCESS_KEY_ID')
    aws_secret_key = os.environ.get('AWS_SECRET_ACCESS_KEY')
    s3_bucket = os.environ.get('S3_BUCKET_NAME')
    
    if aws_access_key and aws_secret_key and s3_bucket:
        print("✅ AWS S3 configurado")
    else:
        print("⚠️  AWS S3 no configurado - Usando imágenes placeholder")
    
   
    db_url = os.environ.get('DATABASE_URL', 'sqlite:///healthybite.db')
    print(f"✅ Base de datos: {db_url}")

@app.route('/debug')
def debug_routes():
    """Debug endpoint para ver todas las rutas disponibles"""
    routes = []
    for rule in app.url_map.iter_rules():
        if rule.endpoint != 'static':
            routes.append({
                'endpoint': rule.endpoint,
                'methods': list(rule.methods),
                'path': str(rule)
            })
    return {
        'total_routes': len(routes),
        'routes': routes
    }

@app.route('/ai-dashboard')
def ai_dashboard_fallback():
    """Ruta de respaldo para Panel IA - redirige a recommendations"""
    from flask import redirect
    return redirect('/recommendations')

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 INICIANDO HEALTHYBITE FLASK SERVER")
    print("=" * 60)
    
    
    check_environment()
    
    print("\n📍 URLs Disponibles:")
    print("   • http://localhost:5000/ (Página Principal)")
    print("   • http://localhost:5000/auth/login (Login)")
    print("   • http://localhost:5000/menu (Menú)")
    print("   • http://localhost:5000/recommendations (Recomendaciones IA)")
    print("   • http://localhost:5000/kitchen (Panel de Cocina)")
    print("   • http://localhost:5000/orders/my-orders (Mis Pedidos)")
    print("   • http://localhost:5000/ai-dashboard (Panel IA - Redirige)")
    print("   • http://localhost:5000/debug (Debug - Ver rutas)")
    
    print("\n🔧 Características Implementadas:")
    print("   ✅ Sistema de autenticación (Tradicional + Google OAuth)")
    print("   ✅ Menú con categorías y filtros avanzados")
    print("   ✅ Sistema de recomendaciones IA personalizadas")
    print("   ✅ Programa de fidelización (Bronce, Plata, Oro)")
    print("   ✅ Panel de cocina en tiempo real")
    print("   ✅ Gestión de pedidos y tracking")
    print("   ✅ Integración AWS S3 para imágenes")
    print("   ✅ Diseño responsive con Bootstrap 5")
    print("   ✅ APIs RESTful completas")
    
    print("\n👤 Usuarios de Prueba:")
    print("   • Email: usuario@ejemplo.com")
    print("   • Nombre: Cualquier nombre")
    print("   • Rol: cliente o cocinero")
    
    print("\n🛠️  Comandos útiles:")
    print("   • python run.py (Iniciar servidor)")
    print("   • python clean_start.py (Reiniciar base de datos)")
    print("   • python train_ml_model.py (Entrenar modelo IA)")
    
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)