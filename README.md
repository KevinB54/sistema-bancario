# Sistema bancario — Tkinter + SQLite

Aplicación de escritorio en Python para **abrir cuentas, depositar, retirar y consultar saldo e historial**. Los datos se guardan en SQLite (`banco.db`) y siguen disponibles al cerrar y volver a abrir el programa.

**Autor:** Kevin Blas Hernandez — Redes Digitales

![Ventana principal](capturas/ventana_principal.png)

---

## 1. Instalación y ejecución desde cero

### Requisitos
- **Python 3.8 o superior.** Ya incluye Tkinter y SQLite, no hay que instalar nada más.
  - Windows: al instalar Python marca **"Add python.exe to PATH"**.
  - Linux: si falta Tkinter → `sudo apt install python3-tk`.

### Pasos
```bash
# 1. Descargar el proyecto
git clone https://github.com/USUARIO/sistema-bancario.git
cd sistema-bancario

# 2. Inicializar la base de datos (elige una)
python crear_base_datos.py         # tablas vacías
python crear_base_datos.py demo    # con 3 cuentas ficticias

# 3. Ejecutar la aplicación  (ARCHIVO PRINCIPAL)
python Banco_con_Interfaz.py

# 4. Ejecutar las pruebas automáticas
python -m unittest -v test_banco.py
```
> Si no haces el paso 2, el programa crea la base vacía solo.

---

## 2. Archivos del proyecto

| Archivo | Contenido |
|---|---|
| `Banco_con_Interfaz.py` | **Archivo principal.** Contiene las 3 clases y abre la ventana. |
| `crear_base_datos.py` | Crea las tablas y, opcionalmente, carga datos ficticios. |
| `test_banco.py` | Pruebas automáticas con `unittest`. |
| `MANUAL_USUARIO.md` | Cómo usar la aplicación. |
| `PRUEBAS.md` | Resultados esperados y obtenidos. |
| `capturas/` | Evidencia en imágenes. |

---

## 3. Clases y cómo colaboran

```
BancoApp  (ventana Tkinter)     → muestra datos y recibe clics
   │ llama a
   ▼
Banco     (reglas bancarias)    → valida nombre e importe, revisa saldo suficiente
   │ llama a
   ▼
BaseDatos (SQLite)              → guarda y consulta cuentas y movimientos
   │
   ▼
banco.db
```

| Clase | Responsabilidad | Métodos |
|---|---|---|
| `BaseDatos` | Conexión a SQLite, crear tablas, guardar y leer. Único lugar con SQL. | `crear_tablas`, `insertar_cuenta`, `obtener_cuenta`, `guardar_movimiento`, `obtener_movimientos` |
| `Banco` | Reglas: nombre completo, importe positivo con 2 decimales, saldo suficiente. | `abrir_cuenta`, `buscar_cuenta`, `depositar`, `retirar`, `historial` |
| `BancoApp` | Construir la ventana, responder a botones, mostrar mensajes. | `crear_cuenta`, `buscar`, `depositar`, `retirar`, `cargar_cuenta` |

**Ejemplo: retiro de $350.00**
1. El usuario escribe `350` y pulsa **Retirar** → `BancoApp.retirar()`.
2. La ventana llama `Banco.retirar("0001", "350")`.
3. `Banco` valida el importe y revisa el saldo. Si no alcanza lanza `ValueError` y **no se toca la base de datos**.
4. Si alcanza, llama `BaseDatos.guardar_movimiento(...)`, que actualiza el saldo e inserta el movimiento **en una misma transacción** (`with self.conexion:`). Si algo falla se hace *rollback*.
5. La ventana actualiza el saldo, el historial y el mensaje de estado.

### Buenas prácticas aplicadas
- Consultas parametrizadas (`?`) para evitar inyección SQL.
- Transacciones: saldo y movimiento se guardan juntos o no se guarda nada.
- Restricciones en las tablas: `CHECK (saldo >= 0)`, llave foránea, llave primaria en `numero`.
- Manejo de errores con `try/except` y mensajes claros al usuario.
- Importes redondeados a 2 decimales en cada operación.

---

## 4. Base de datos

```
cuentas                          movimientos
──────────────────────           ───────────────────────────────
numero  TEXT  PK   ◄───────────  numero_cuenta  TEXT  FK
titular TEXT                     id             INTEGER PK
saldo   REAL (>= 0)              tipo   Apertura | Depósito | Retiro
fecha_apertura TEXT              importe, saldo_resultante  REAL
                                 fecha          TEXT
```
Una cuenta tiene muchos movimientos (relación 1 a N).
