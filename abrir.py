"""
Khan Academy — Módulo de Retroalimentación Conceptual Adaptativa
Ejecuta con: python abrir.py
"""
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
import os, sys, json, hashlib, logging, webbrowser, threading, time
from datetime import datetime

# Consola Windows (cp1252): evitar fallo al imprimir emojis/acentos
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

# ======================== CONFIGURACIÓN ========================
app = Flask(__name__)
app.secret_key = "khan_academy_secret_key_2026"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "login.log")
CREDENTIALS_FILE = os.path.join(BASE_DIR, "credentials.json")
INDEX_HTML = os.path.join(BASE_DIR, "index.html")

# Configurar logging
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# ======================== FUNCIONES AUXILIARES ========================
def hash_password(password):
    """Hashear contraseña con SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def load_credentials():
    """Cargar credenciales desde archivo"""
    if os.path.exists(CREDENTIALS_FILE):
        try:
            with open(CREDENTIALS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_credentials(credentials):
    """Guardar credenciales en archivo"""
    try:
        with open(CREDENTIALS_FILE, 'w') as f:
            json.dump(credentials, f, indent=4)
    except Exception as e:
        logging.error(f"Error al guardar credenciales: {e}")

# ======================== RUTAS FLASK ========================
@app.route('/')
def index():
    """Redirige a login si no está autenticado"""
    if 'usuario' in session:
        return redirect(url_for('prototipo'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if request.method == 'POST':
        data = request.get_json()
        usuario = data.get('usuario', '').strip()
        contraseña = data.get('contraseña', '').strip()
        
        if not usuario or not contraseña:
            return jsonify({'éxito': False, 'mensaje': '❌ Usuario y contraseña requeridos'}), 400
        
        credentials = load_credentials()
        contraseña_hash = hash_password(contraseña)
        
        if usuario in credentials and credentials[usuario] == contraseña_hash:
            session['usuario'] = usuario
            logging.info(f"Login exitoso para usuario: {usuario}")
            return jsonify({'éxito': True, 'mensaje': '✅ Bienvenido!'})
        else:
            logging.warning(f"Intento fallido de login para usuario: {usuario}")
            return jsonify({'éxito': False, 'mensaje': '❌ Usuario o contraseña incorrectos'}), 401
    
    return render_template('login.html')

@app.route('/registro', methods=['POST'])
def registro():
    """Registrar nuevo usuario"""
    data = request.get_json()
    usuario = data.get('usuario', '').strip()
    contraseña = data.get('contraseña', '').strip()
    
    if not usuario or not contraseña:
        return jsonify({'éxito': False, 'mensaje': '❌ Usuario y contraseña requeridos'}), 400
    
    if len(contraseña) < 4:
        return jsonify({'éxito': False, 'mensaje': '❌ La contraseña debe tener al menos 4 caracteres'}), 400
    
    credentials = load_credentials()
    
    if usuario in credentials:
        logging.warning(f"Intento de registrar usuario existente: {usuario}")
        return jsonify({'éxito': False, 'mensaje': '❌ El usuario ya existe'}), 409
    
    contraseña_hash = hash_password(contraseña)
    credentials[usuario] = contraseña_hash
    save_credentials(credentials)
    
    session['usuario'] = usuario
    logging.info(f"Nuevo usuario registrado: {usuario}")
    return jsonify({'éxito': True, 'mensaje': '✅ Usuario registrado exitosamente!'})

@app.route('/prototipo')
def prototipo():
    """Página del prototipo (protegida)"""
    if 'usuario' not in session:
        return redirect(url_for('login'))
    
    # Servir index.html como archivo estático
    return send_file(INDEX_HTML, mimetype='text/html')

@app.route('/api/user')
def api_user():
    """API que devuelve el usuario actual"""
    if 'usuario' in session:
        return jsonify({'usuario': session['usuario']})
    return jsonify({'usuario': None}), 401

@app.route('/logout')
def logout():
    """Cerrar sesión"""
    usuario = session.get('usuario', 'desconocido')
    session.clear()
    logging.info(f"Logout para usuario: {usuario}")
    return redirect(url_for('login'))

# ======================== INICIA SERVIDOR ========================
def abrir_navegador():
    """Espera a que el servidor esté listo y abre el navegador"""
    time.sleep(1)
    print("\n🦉 Abriendo Khan Academy — Prototipo de mejora...")
    print("🌐 Accediendo a: http://localhost:5000\n")
    webbrowser.open('http://localhost:5000')

if __name__ == "__main__":
    print("="*50)
    print("🔐 Khan Academy — Sistema de Autenticación")
    print("="*50)
    print("\n⏳ Iniciando servidor...")
    
    # Abrir navegador en un thread separado
    thread = threading.Thread(target=abrir_navegador, daemon=True)
    thread.start()
    
    try:
        logging.info("Servidor iniciado")
        app.run(debug=False, port=5000, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n⚠️  Servidor detenido por el usuario.")
        logging.info("Servidor interrumpido")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        logging.error(f"Error del servidor: {e}")
        sys.exit(1)
