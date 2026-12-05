# Manual de usuario — Sistema bancario

## Abrir el programa
```bash
python Banco_con_Interfaz.py
```

La ventana **Operaciones bancarias** tiene cuatro zonas:

| Zona | Para qué sirve |
|---|---|
| **Abrir cuenta** | Crear una cuenta nueva. |
| **Consultar cuenta** | Buscar o elegir una cuenta existente. |
| **Saldo e importe** | Ver el saldo, depositar y retirar. |
| **Historial de movimientos** | Ver las operaciones de la cuenta. |

Abajo aparece un mensaje: **verde** si todo salió bien, **rojo** si hubo un error. Los errores también salen en una ventana emergente.

## 1. Abrir una cuenta
1. Escribe el nombre completo en **Nombre del titular** (ejemplo: `Kevin Blas`).
2. Pulsa **Crear cuenta**.
3. Se asigna un número único (`0001`, `0002`…) y el saldo inicia en **$0.00**. La cuenta queda seleccionada.

Errores: nombre vacío, una sola palabra o con números.

## 2. Buscar una cuenta
Escribe el número (`1`, `01` o `0001`) y pulsa **Buscar**, o elige la cuenta en la lista desplegable. Se muestran el titular, el saldo y el historial.

## 3. Depositar
Escribe el importe en **Importe (MXN)** y pulsa **Depositar**.

## 4. Retirar
Escribe el importe y pulsa **Retirar**. Si el importe es mayor que el saldo aparece **"Saldo insuficiente"** y no cambia nada. Puedes retirar todo el saldo y quedará en **$0.00**.

**Reglas del importe:** número mayor que 0, máximo dos decimales (`350.50` sí, `350.555` no). Se aceptan `$` y comas (`$1,000.00`).

## 5. Historial
Muestra fecha y hora, tipo de operación, importe y el saldo que quedó después de cada movimiento.

## 6. Cerrar
Pulsa la **X** de la ventana y confirma. Todo queda guardado en `banco.db`; al abrir de nuevo, los datos siguen ahí.
