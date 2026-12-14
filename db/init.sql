CREATE TABLE clientes (
    id_cliente SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(20),
    direccion TEXT
);


CREATE TABLE empleados (
    id_empleado SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    rol VARCHAR(50) NOT NULL, 
    turno VARCHAR(20) NOT NULL 
);


CREATE TABLE productos (
    id_producto SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL, 
    precio NUMERIC(10, 2) NOT NULL,
    disponible BOOLEAN DEFAULT TRUE
);


CREATE TABLE pedidos (
    id_pedido SERIAL PRIMARY KEY,
    fecha_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tipo_pedido VARCHAR(20) NOT NULL, 
    estado VARCHAR(20) DEFAULT 'pendiente', 
    pagado BOOLEAN DEFAULT FALSE,
    id_cliente INT REFERENCES clientes(id_cliente) ON DELETE SET NULL,
    id_empleado INT REFERENCES empleados(id_empleado) ON DELETE SET NULL
);


CREATE TABLE detalle_pedido (
    id_detalle SERIAL PRIMARY KEY,
    id_pedido INT NOT NULL REFERENCES pedidos(id_pedido) ON DELETE CASCADE,
    id_producto INT NOT NULL REFERENCES productos(id_producto) ON DELETE RESTRICT,
    cantidad INT NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(10, 2) NOT NULL,
    notas TEXT 
);



INSERT INTO clientes (nombre, telefono, direccion) VALUES
('Juan Pérez', '9531112233', 'Calle Porfirio Díaz 12, Centro'),
('María López', '9534445566', 'Av. Trujano 45'),
('Carlos Gómez', '9537778899', 'Col. La Merced 8'),
('Ana Hernández', '9530001122', 'Barrio de Guadalupe 20');

INSERT INTO empleados (nombre, rol, turno) VALUES
('Pedro Sánchez', 'pastorero', 'nocturno'),
('Laura Morales', 'mesero', 'vespertino'),
('Luis Ramírez', 'repartidor', 'nocturno'),
('Sofía Castro', 'cocinero', 'vespertino');

INSERT INTO productos (nombre, categoria, precio, disponible) VALUES
('Taco al Pastor', 'tacos', 18.00, TRUE),
('Taco de Bistec', 'tacos', 22.00, TRUE),
('Gringa de Pastor', 'gringas', 55.00, TRUE),
('Torta de Bistec', 'tortas', 65.00, TRUE),
('Quesadilla de Pastor', 'quesadillas', 45.00, TRUE),
('Agua de Horchata', 'bebidas', 25.00, TRUE),
('Refresco de Vidrio', 'bebidas', 25.00, TRUE);

INSERT INTO pedidos (tipo_pedido, estado, pagado, id_cliente, id_empleado) VALUES
('local', 'entregado', TRUE, 1, 2),
('domicilio', 'pendiente', FALSE, 2, 3),
('local', 'entregado', TRUE, 3, 2),
('domicilio', 'cancelado', FALSE, 4, 3),
('local', 'entregado', TRUE, 1, 2);

INSERT INTO detalle_pedido (id_pedido, id_producto, cantidad, precio_unitario, notas) VALUES
(1, 1, 5, 18.00, 'Con todo, salsa roja'),
(1, 6, 1, 25.00, 'Bien fría'),
(2, 3, 2, 55.00, 'Sin cebolla, salsa verde aparte'),
(2, 7, 2, 25.00, ''),
(3, 4, 1, 65.00, 'Con aguacate'),
(3, 2, 3, 22.00, 'Bien dorados'),
(4, 5, 2, 45.00, 'Cancelado por el cliente'),
(5, 1, 4, 18.00, 'Sin piña'),
(5, 3, 1, 55.00, 'Con todo');