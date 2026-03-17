# HealthyBite Flask 🥗

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0%2B-lightgrey)](https://flask.palletsprojects.com/)

Bienvenido a **HealthyBite**, una aplicación web desarrollada con Flask que te ayuda a [**"Healthy Bite es una aplicación web desarrollada en Flask que representa un ecosistema completo de bienestar alimentario. El sistema integra un motor de recomendaciones con Inteligencia Artificial, autenticación con Google OAuth, almacenamiento en la nube con AWS S3, y un sistema de gestión de pedidos en tiempo real."**]. Este proyecto integra un modelo de Machine Learning para ofrecer una experiencia inteligente a sus usuarios.

## ✨ Características Principales

*   **Autenticación de Usuarios:** Sistema de registro y login (gestionado en `app/`).
*   **Modelo de Datos:** Definición de usuarios, comidas y más usando SQLAlchemy (ver `models.py`).
*   **Machine Learning Integrado:** Un modelo entrenado para [**"predecir preferencias alimenticias"**] (código en `train_ml_model.py`).
*   **Configuración Centralizada:** Todas las configuraciones de la app se manejan desde `config.py`.
*   **Base de Datos:** Scripts para inicializar la base de datos (`init_db.py`).

## 🚀 Primeros Pasos

Sigue estas instrucciones para poner el proyecto en marcha en tu máquina local.

### Prerrequisitos

*   Python (versión 3.8 o superior recomendada)
*   pip (gestor de paquetes de Python)
*   Git (opcional, para clonar el repositorio)

### Instalación

1.  **Clona el repositorio** (o descarga el código fuente):
    ```bash
    git clone https://github.com/Agustiin04/HealthyBite-Flask.git
    cd HealthyBite-Flask