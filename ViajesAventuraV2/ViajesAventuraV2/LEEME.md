# Viajes Aventura - ES4 TI3021

Sistema de consola en Python para gestionar destinos, paquetes turísticos y reservas, con login seguro y base de datos Oracle.

## Estructura
```
ViajesAventura/
├── main.py                 -> menú de acceso, menú administrador y menú cliente
├── crear_admin.py          -> crea el primer administrador (se usa una vez)
├── validaciones.py         -> email, RUT, teléfono, contraseña, fechas, montos, IDs
├── bd.sql                  -> tablas de Oracle
├── requirements.txt        -> oracledb, bcrypt
├── models/                 -> clases del diagrama UML
│   ├── usuario.py          -> Usuario (padre): autenticar(), registrar()
│   ├── cliente.py          -> Cliente(Usuario): ver_historial()
│   ├── administrador.py    -> Administrador(Usuario)
│   ├── destino.py          -> Destino: crear(), modificar(), eliminar(), listar()
│   ├── paquete.py          -> Paquete: calcular_costo(), consultar_disponibilidad() + CRUD
│   └── reserva.py          -> Reserva: crear_reserva(), cancelar(), guardar_en_bd()
└── database/               -> acceso a Oracle (DAO)
    ├── conexion_bd.py
    ├── usuario_dao.py
    ├── destino_dao.py
    ├── paquete_dao.py
    └── reserva_dao.py
```

## Cómo ejecutar
1. `python -m pip install -r requirements.txt`
2. Ejecutar `bd.sql` en SQL Developer.
3. Definir las variables de entorno (una sola vez, y luego reiniciar VS Code):
   ```
   setx ORACLE_USER "tu_usuario"
   setx ORACLE_PASSWORD "tu_contraseña"
   setx ORACLE_DSN "localhost:1521/xe"
   ```
4. `python crear_admin.py` (solo la primera vez)
5. `python main.py`

Las fechas se escriben como `dd-mm-aaaa`. Los errores técnicos quedan en `errores.log`.
