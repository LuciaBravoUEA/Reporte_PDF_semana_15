# services/producto_service.py
from conexion.conexion import conectar_mysql

# --- OBTENER TODOS LOS PRODUCTOS ---
def obtener_productos():
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM productos")
    resultados = cursor.fetchall()  # DictCursor ya devuelve diccionarios
    conexion.close()
    return resultados

# --- INSERTAR PRODUCTO ---
def insertar_producto(nombre, cantidad, precio, imagen):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    sql = "INSERT INTO productos (nombre, cantidad, precio, Imagen) VALUES (%s, %s, %s, %s)"
    cursor.execute(sql, (nombre, cantidad, precio, imagen))
    conexion.commit()
    conexion.close()

# --- OBTENER PRODUCTO POR ID ---
def obtener_producto_por_id(id):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM productos WHERE id = %s", (id,))
    producto = cursor.fetchone()
    conexion.close()
    return producto

# --- ACTUALIZAR PRODUCTO ---
def actualizar_producto(id, nombre, cantidad, precio, imagen):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    sql = "UPDATE productos SET nombre=%s, cantidad=%s, precio=%s, Imagen=%s WHERE id=%s"
    cursor.execute(sql, (nombre, cantidad, precio, imagen, id))
    conexion.commit()
    conexion.close()

# --- ELIMINAR PRODUCTO ---
def eliminar_producto(id):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM productos WHERE id=%s", (id,))
    conexion.commit()
    conexion.close()