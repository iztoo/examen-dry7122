import os
from flask import Flask, render_template_string, request, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'clave_secreta_examen_dry7122'

# Configuración de la Base de Datos SQLite
db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'usuarios_examen.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo de la Base de Datos para almacenar usuarios y contraseñas en Hash
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)

# Interfaz HTML minimalista integrada en el script
TEMPLATE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Examen DRY7122 - Login</title>
    <style>
        body { font-family: Arial, sans-serif; background-color: #f4f4f9; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .login-box { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); width: 300px; }
        h2 { text-align: center; color: #333; }
        input[type="text"], input[type="password"] { width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #ccc; border-radius: 4px; box-sizing: border-box; }
        button { width: 100%; padding: 10px; background-color: #007bff; border: none; color: white; font-size: 16px; border-radius: 4px; cursor: pointer; }
        button:hover { background-color: #0056b3; }
        .message { padding: 10px; margin-bottom: 15px; border-radius: 4px; text-align: center; font-size: 14px; }
        .error { background-color: #f8d7da; color: #721c24; }
        .success { background-color: #d4edda; color: #155724; }
    </style>
</head>
<body>
    <div class="login-box">
        <h2>Validación de Integrantes</h2>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="message {{ 'error' if category == 'danger' else 'success' }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        <form method="POST" action="/login">
            <input type="text" name="username" placeholder="Nombre del Integrante" required>
            <input type="password" name="password" placeholder="Contraseña" required>
            <button type="submit">Validar Usuario</button>
        </form>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(TEMPLATE_HTML)

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username').strip()
    password = request.form.get('password')
    
    # Buscar el usuario en la Base de Datos SQL
    usuario = Usuario.query.filter_by(nombre=username).first()
    
    # Validación segura mediante hash de contraseñas
    if usuario and check_password_hash(usuario.password_hash, password):
        flash(f"¡Validación Exitosa! Bienvenido {usuario.nombre}.", "success")
    else:
        flash("Usuario no autorizado o contraseña incorrecta.", "danger")
        
    return redirect('/')

def inicializar_base_datos():
    """Crea la base de datos e inserta los integrantes con contraseñas seguras en Hash"""
    with app.app_context():
        # Forzar recreación limpia eliminando registros viejos si existen
        if os.path.exists(db_path):
            os.remove(db_path)
            
        db.create_all()
        
        # Lista de integrantes reales del examen
        integrantes_examen = [
            {"nombre": "iztoo", "password": "ClaveExamen7122!"},
            {"nombre": "vicente flores", "password": "12345678"}
        ]
        
        for integrante in integrantes_examen:
            hash_clave = generate_password_hash(integrante["password"], method='pbkdf2:sha256')
            nuevo_usuario = Usuario(nombre=integrante["nombre"], password_hash=hash_clave)
            db.session.add(nuevo_usuario)
        
        db.session.commit()
        print(f"[+] Base de datos creada con tus integrantes en: {db_path}")

if __name__ == '__main__':
    inicializar_base_datos()
    print("[+] Iniciando Servidor Web del Examen en el puerto 5800...")
    app.run(host='0.0.0.0', port=5800, debug=True)
