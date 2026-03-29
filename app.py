from flask import Flask, render_template, request, redirect, send_file
import sqlite3, os, json, csv
from conexion.conexion import conectar as conectar_mysql

# Flask-Login
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user

# HASH
from werkzeug.security import generate_password_hash, check_password_hash

# PDF
from fpdf import FPDF

app = Flask(__name__)
app.secret_key = "clave_secreta"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"


# MODELO USUARIO

class Usuario(UserMixin):
    def __init__(self, id_usuario, nombre, email, password):
        self.id = id_usuario
        self.nombre = nombre
        self.email = email
        self.password = password

# CARGAR USUARIO

@login_manager.user_loader
def load_user(user_id):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE id_usuario=%s", (user_id,))
    user = cursor.fetchone()
    conexion.close()

    if user:
        return Usuario(user['id_usuario'], user['nombre'], user['Email'], user['password'])
    return None

# LOGIN

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conexion = conectar_mysql()
        cursor = conexion.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE Email=%s", (email,))
        user = cursor.fetchone()
        conexion.close()

        if user and check_password_hash(user['password'], password):
            usuario = Usuario(user['id_usuario'], user['nombre'], user['Email'], user['password'])
            login_user(usuario)
            return redirect('/')
        else:
            return "Credenciales incorrectas"

    return render_template('login.html')


# LOGOUT

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect('/login')


# REGISTRO

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conexion = conectar_mysql()
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nombre, Email, password) VALUES (%s,%s,%s)",
            (nombre, email, password)
        )
        conexion.commit()
        conexion.close()

        return redirect('/login')

    return render_template('registro.html')


# SQLITE INVENTARIO

def conectar():
    return sqlite3.connect("inventario.db")

with conectar() as conn:
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto TEXT NOT NULL,
            precio REAL NOT NULL,
            cantidad INTEGER NOT NULL
        )
    """)
    conn.commit()


# RUTAS GENERALES

@app.route('/')
def inicio():
    return render_template("index.html")

@app.route('/about')
def about():
    return render_template("about.html")


# PERSISTENCIA 

@app.route('/persistencia')
@login_required
def persistencia():
    datos = []

    if os.path.exists("datos.json"):
        with open("datos.json", "r") as f:
            datos = json.load(f)

    return render_template("persistencia.html", datos=datos)

@app.route('/guardar_archivos', methods=['POST'])
@login_required
def guardar_archivos():
    nombre = request.form['nombre']
    precio = request.form['precio']
    cantidad = request.form['cantidad']

    producto = {
        "nombre": nombre,
        "precio": precio,
        "cantidad": cantidad
    }

    # JSON
    archivo_json = "datos.json"

    if os.path.exists(archivo_json):
        with open(archivo_json, "r") as f:
            datos = json.load(f)
    else:
        datos = []

    datos.append(producto)

    with open(archivo_json, "w") as f:
        json.dump(datos, f, indent=4)

    # CSV
    archivo_csv = "datos.csv"
    existe = os.path.exists(archivo_csv)

    with open(archivo_csv, "a", newline="") as f:
        writer = csv.writer(f)

        if not existe:
            writer.writerow(["Nombre", "Precio", "Cantidad"])

        writer.writerow([nombre, precio, cantidad])

    return redirect('/persistencia')


# INVENTARIO SQLITE

@app.route('/inventario')
@login_required
def inventario():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM inventario")
    productos = cursor.fetchall()
    conn.close()
    return render_template("inventario.html", productos=productos)


# USUARIOS MYSQL

@app.route('/usuarios_mysql')
@login_required
def usuarios_mysql():
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM usuarios")
    usuarios = cursor.fetchall()
    conexion.close()
    return render_template("usuarios_mysql.html", usuarios=usuarios)


# PRODUCTOS MYSQL

@app.route('/productos_mysql')
@login_required
def productos_mysql():
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    conexion.close()
    return render_template("productos_mysql.html", productos=productos)


# AGREGAR PRODUCTO

@app.route('/agregar_producto', methods=['GET', 'POST'])
@login_required
def agregar_producto_route():
    if request.method == 'POST':
        nombre = request.form['nombre']
        cantidad = request.form['cantidad']
        precio = request.form['precio']

        conexion = conectar_mysql()
        cursor = conexion.cursor()
        cursor.execute(
            "INSERT INTO productos (nombre, cantidad, precio) VALUES (%s,%s,%s)",
            (nombre, cantidad, precio)
        )
        conexion.commit()
        conexion.close()

        return redirect('/productos_mysql')

    return render_template('agregar.html')


# EDITAR PRODUCTO

@app.route('/editar_producto/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_producto_route(id):
    conexion = conectar_mysql()
    cursor = conexion.cursor()

    if request.method == 'POST':
        nombre = request.form['nombre']
        cantidad = request.form['cantidad']
        precio = request.form['precio']

        cursor.execute(
            "UPDATE productos SET nombre=%s, cantidad=%s, precio=%s WHERE id=%s",
            (nombre, cantidad, precio, id)
        )
        conexion.commit()
        conexion.close()
        return redirect('/productos_mysql')

    cursor.execute("SELECT * FROM productos WHERE id=%s", (id,))
    producto = cursor.fetchone()
    conexion.close()

    return render_template('editar.html', producto=producto)


# ELIMINAR PRODUCTO

@app.route('/eliminar_producto/<int:id>', methods=['POST'])
@login_required
def eliminar_producto_route(id):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM productos WHERE id=%s", (id,))
    conexion.commit()
    conexion.close()
    return redirect('/productos_mysql')


# PDF

@app.route('/reporte_productos')
@login_required
def reporte_productos():
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    conexion.close()

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "Reporte de Productos", ln=True, align="C")
    pdf.ln(10)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(40, 10, "ID", 1)
    pdf.cell(70, 10, "Nombre", 1)
    pdf.cell(30, 10, "Cantidad", 1)
    pdf.cell(30, 10, "Precio", 1)
    pdf.ln()

    pdf.set_font("Arial", "", 12)
    for p in productos:
        pdf.cell(40, 10, str(p['id']), 1)
        pdf.cell(70, 10, p['nombre'], 1)
        pdf.cell(30, 10, str(p['cantidad']), 1)
        pdf.cell(30, 10, str(p['precio']), 1)
        pdf.ln()

    pdf_path = os.path.join("static", "reporte_productos.pdf")
    pdf.output(pdf_path)

    return send_file(pdf_path)


# EJECUTAR

if __name__ == '__main__':
    app.run(debug=True)