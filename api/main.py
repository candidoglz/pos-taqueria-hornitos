import os
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="POS Taquería Hornito's API")

# Conexión a PostgreSQL 
def get_connection():
    try:
        return psycopg2.connect(
            host=os.getenv("DB_HOST", "db"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "taqueria_pos"),
            user=os.getenv("DB_USER", "admin"),
            password=os.getenv("DB_PASS", "password123"),
            cursor_factory=RealDictCursor
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error conectando a la BD: {e}")
    
class ProductoCreate(BaseModel):
    nombre: str
    categoria: str
    precio: float
    disponible: bool = True

class ProductoUpdate(BaseModel):
    nombre: Optional[str] = None
    categoria: Optional[str] = None
    precio: Optional[float] = None
    disponible: Optional[bool] = None


@app.get("/")
def inicio():
    return {"mensaje": "API de Taquería Hornito's funcionando. Ve a /docs para probar."}


@app.get("/productos")
def listar_productos():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM productos ORDER BY id_producto;")
    datos = cur.fetchall()
    cur.close()
    conn.close()
    return datos

@app.post("/productos", status_code=201)
def crear_producto(prod: ProductoCreate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO productos (nombre, categoria, precio, disponible) VALUES (%s, %s, %s, %s) RETURNING *;",
        (prod.nombre, prod.categoria, prod.precio, prod.disponible)
    )
    nuevo = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return nuevo

@app.put("/productos/{id_producto}")
def actualizar_producto(id_producto: int, prod: ProductoUpdate):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM productos WHERE id_producto = %s;", (id_producto,))
    actual = cur.fetchone()
    if not actual:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    nombre = prod.nombre if prod.nombre is not None else actual["nombre"]
    categoria = prod.categoria if prod.categoria is not None else actual["categoria"]
    precio = prod.precio if prod.precio is not None else actual["precio"]
    disponible = prod.disponible if prod.disponible is not None else actual["disponible"]

    cur.execute(
        "UPDATE productos SET nombre=%s, categoria=%s, precio=%s, disponible=%s WHERE id_producto=%s RETURNING *;",
        (nombre, categoria, precio, disponible, id_producto)
    )
    actualizado = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    return actualizado

@app.delete("/productos/{id_producto}")
def eliminar_producto(id_producto: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM productos WHERE id_producto = %s RETURNING id_producto;", (id_producto,))
    eliminado = cur.fetchone()
    if not eliminado:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    conn.commit()
    cur.close()
    conn.close()
    return {"mensaje": f"Producto {id_producto} eliminado"}




@app.get("/consultas/1-ventas-totales")
def consulta_1_ventas_totales():
    query = """
        SELECT COALESCE(SUM(dp.cantidad * dp.precio_unitario), 0) AS ventas_totales
        FROM pedidos p
        JOIN detalle_pedido dp ON p.id_pedido = dp.id_pedido
        WHERE p.estado = 'entregado' AND p.pagado = TRUE;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/2-producto-mas-vendido")
def consulta_2_producto_mas_vendido():
    query = """
        SELECT pr.nombre, pr.categoria, SUM(dp.cantidad) AS total_vendido
        FROM detalle_pedido dp
        JOIN productos pr ON dp.id_producto = pr.id_producto
        JOIN pedidos p ON dp.id_pedido = p.id_pedido
        WHERE p.estado != 'cancelado'
        GROUP BY pr.id_producto, pr.nombre, pr.categoria
        ORDER BY total_vendido DESC
        LIMIT 5;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/3-pedidos-pendientes")
def consulta_3_pedidos_pendientes():
    query = """
        SELECT p.id_pedido, c.nombre AS cliente, c.telefono, p.tipo_pedido, p.fecha_hora
        FROM pedidos p
        LEFT JOIN clientes c ON p.id_cliente = c.id_cliente
        WHERE p.estado = 'pendiente'
        ORDER BY p.fecha_hora ASC;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/4-gasto-por-cliente")
def consulta_4_gasto_por_cliente():
    query = """
        SELECT c.nombre AS cliente, COUNT(DISTINCT p.id_pedido) AS num_pedidos,
               COALESCE(SUM(dp.cantidad * dp.precio_unitario), 0) AS total_gastado
        FROM clientes c
        LEFT JOIN pedidos p ON c.id_cliente = p.id_cliente AND p.estado != 'cancelado'
        LEFT JOIN detalle_pedido dp ON p.id_pedido = dp.id_pedido
        GROUP BY c.id_cliente, c.nombre
        ORDER BY total_gastado DESC;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/5-ventas-por-categoria")
def consulta_5_ventas_por_categoria():
    query = """
        SELECT pr.categoria, SUM(dp.cantidad) AS unidades,
               SUM(dp.cantidad * dp.precio_unitario) AS ingresos
        FROM detalle_pedido dp
        JOIN productos pr ON dp.id_producto = pr.id_producto
        JOIN pedidos p ON dp.id_pedido = p.id_pedido
        WHERE p.estado != 'cancelado'
        GROUP BY pr.categoria
        ORDER BY ingresos DESC;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/6-pedidos-por-empleado")
def consulta_6_pedidos_por_empleado():
    query = """
        SELECT e.nombre AS empleado, e.rol, COUNT(p.id_pedido) AS total_pedidos
        FROM empleados e
        LEFT JOIN pedidos p ON e.id_empleado = p.id_empleado
        GROUP BY e.id_empleado, e.nombre, e.rol
        ORDER BY total_pedidos DESC;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/7-local-vs-domicilio")
def consulta_7_local_vs_domicilio():
    query = """
        SELECT tipo_pedido, COUNT(*) AS cantidad_pedidos
        FROM pedidos
        WHERE estado != 'cancelado'
        GROUP BY tipo_pedido;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/8-pedidos-cancelados")
def consulta_8_pedidos_cancelados():
    query = """
        SELECT p.id_pedido, c.nombre AS cliente, pr.nombre AS producto,
               dp.cantidad, dp.notas
        FROM pedidos p
        LEFT JOIN clientes c ON p.id_cliente = c.id_cliente
        JOIN detalle_pedido dp ON p.id_pedido = dp.id_pedido
        JOIN productos pr ON dp.id_producto = pr.id_producto
        WHERE p.estado = 'cancelado';
    """
    return ejecutar_consulta(query)


@app.get("/consultas/9-ticket-promedio")
def consulta_9_ticket_promedio():
    query = """
        SELECT ROUND(AVG(total_pedido), 2) AS ticket_promedio
        FROM (
            SELECT p.id_pedido, SUM(dp.cantidad * dp.precio_unitario) AS total_pedido
            FROM pedidos p
            JOIN detalle_pedido dp ON p.id_pedido = dp.id_pedido
            WHERE p.estado != 'cancelado'
            GROUP BY p.id_pedido
        ) sub;
    """
    return ejecutar_consulta(query)


@app.get("/consultas/10-productos-sin-ventas")
def consulta_10_productos_sin_ventas():
    query = """
        SELECT pr.id_producto, pr.nombre, pr.categoria, pr.precio
        FROM productos pr
        LEFT JOIN detalle_pedido dp ON pr.id_producto = dp.id_producto
        WHERE dp.id_producto IS NULL;
    """
    return ejecutar_consulta(query)


def ejecutar_consulta(query: str):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(query)
    datos = cur.fetchall()
    cur.close()
    conn.close()
    return datos