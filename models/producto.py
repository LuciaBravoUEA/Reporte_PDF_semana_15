# models/producto.py
from conexion.conexion import conectar_mysql

def obtener_productos():
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM productos")
    columnas = [col[0] for col in cursor.description]
    resultados = [dict(zip(columnas, row)) for row in cursor.fetchall()]
    conexion.close()
    return resultados

def obtener_producto_por_id(id):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM productos WHERE id = %s", (id,))
    row = cursor.fetchone()
    producto = dict(zip([col[0] for col in cursor.description], row)) if row else None
    conexion.close()
    return producto

def insertar_producto(nombre, cantidad, precio, imagen):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    sql = "INSERT INTO productos (nombre, cantidad, precio, Imagen) VALUES (%s, %s, %s, %s)"
    cursor.execute(sql, (nombre, cantidad, precio, imagen))
    conexion.commit()
    conexion.close()

def actualizar_producto(id, nombre, cantidad, precio, imagen):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    sql = "UPDATE productos SET nombre=%s, cantidad=%s, precio=%s, Imagen=%s WHERE id=%s"
    cursor.execute(sql, (nombre, cantidad, precio, imagen, id))
    conexion.commit()
    conexion.close()

def eliminar_producto(id):
    conexion = conectar_mysql()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM productos WHERE id=%s", (id,))
    conexion.commit()
    conexion.close()