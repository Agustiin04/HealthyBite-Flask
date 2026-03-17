class ImageService:
    def __init__(self):
        self.image_base_url = "https://images.unsplash.com"
        self.dish_images = {
            
            1: 'photo-1546793665-c74683f339c1',  # Ensalada
            2: 'photo-1512621776951-a57141f2eefd',  # Bowl Vegano
            3: 'photo-1504674900247-0877df9cc836',  # Pollo Proteico
            4: 'photo-1565299624946-b28f40a0ae38',  # Wrap de Pavo
            5: 'photo-1467003909585-2f8a72700288',  # Salmón
            6: 'photo-1490645935967-10de6ba17061',  # Bowl Keto
            7: 'photo-1546069901-ba9599a7e63c',     # Smoothie
            8: 'photo-1565958011703-44f9829ba187',  # Pasta Integral
            9: 'photo-1476224203421-9ac39bcb3327',  # Sopa
            10: 'photo-1563379926898-05f4575a45d8', # Sandwich
            11: 'photo-1555939594-58d7cb561ad1',    # Postre Saludable
            12: 'photo-1565299583863-daaa5f96f1e6'  # Pizza Saludable
        }
        
        
        self.category_images = {
            'Saludable': 'photo-1546793665-c74683f339c1',
            'Vegano': 'photo-1512621776951-a57141f2eefd',
            'Alto en Proteína': 'photo-1504674900247-0877df9cc836',
            'Rápido': 'photo-1565299624946-b28f40a0ae38',
            'Bajo en Carbohidratos': 'photo-1467003909585-2f8a72700288',
            'Keto': 'photo-1490645935967-10de6ba17061',
            'Sin Gluten': 'photo-1546069901-ba9599a7e63c',
            'Vegetariano': 'photo-1565958011703-44f9829ba187'
        }
        
    def get_dish_image(self, dish_id, category=None):
        """Obtener imagen específica para un plato"""
        
        image_slug = self.dish_images.get(dish_id)
        
        if not image_slug and category:
            image_slug = self.category_images.get(category, 'photo-1546793665-c74683f339c1')
        
        if not image_slug:
            image_slug = 'photo-1546793665-c74683f339c1'
            
        return f"{self.image_base_url}/{image_slug}?w=400&h=300&fit=crop"
    
    def get_placeholder_url(self):
        """Obtener URL de imagen placeholder por defecto"""
        return "https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400&h=300&fit=crop"

image_service = ImageService()