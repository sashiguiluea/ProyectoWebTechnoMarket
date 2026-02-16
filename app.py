# app.py
from flask import Flask, render_template

# Crear una instancia de la aplicación Flask
app = Flask(__name__)

# Ruta para la página de inicio
@app.route('/')
def index():
    """Renderizar la página de inicio"""
    return render_template('index.html')

# Ruta para la página "Acerca de"
@app.route('/about')
def about():
    """Renderizar la página acerca de nosotros"""
    return render_template('about.html')

# Ruta para la página de productos
@app.route('/producto')
def producto():
    """Renderizar la página de productos"""
    return render_template('producto.html')

# Ruta para la página de categorías
@app.route('/categoria')
def categoria():
    """Renderizar la página de categorías"""
    return render_template('categoria.html')

# Ruta para la página de clientes
@app.route('/cliente')
def cliente():
    """Renderizar la página de clientes"""
    return render_template('cliente.html')

# Ruta para la página de empleados
@app.route('/empleados')
def empleados():
    """Renderizar la página de empleados"""
    return render_template('empleados.html')

# Ruta para la página de ventas
@app.route('/ventas')
def ventas():
    """Renderizar la página de ventas"""
    return render_template('ventas.html')

# Ruta para la página de login
@app.route('/login')
def login():
    """Renderizar la página de login"""
    return render_template('login.html')

# Punto de entrada principal
if __name__ == '__main__':
    # Ejecutar la aplicación en modo debug
    app.run(debug=True)
