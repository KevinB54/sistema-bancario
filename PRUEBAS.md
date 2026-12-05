# Evidencia de pruebas

## 1. Pruebas mínimas en la interfaz

Preparación: empezar con la base vacía (borrar `banco.db` si existe) y ejecutar `python Banco_con_Interfaz.py`.

| # | Caso | Pasos | Resultado esperado | Resultado obtenido | Evidencia |
|---|---|---|---|---|---|
| P1 | Abrir cuenta | Escribir `Kevin Blas` → **Crear cuenta** | Cuenta `0001`, saldo **$0.00**, historial con "Apertura" | ✅ Cuenta 0001, titular Kevin Blas, saldo $0.00, historial con Apertura | `capturas/p1_apertura.png` |
| P2 | Depósito y retiro | `1000` → **Depositar**; `350` → **Retirar** | Saldo **$1,000.00** y luego **$650.00** | ✅ Saldo $1,000.00 y luego $650.00; 2 movimientos nuevos | `capturas/p2_deposito_retiro.png` |
| P3 | Retiro mayor al saldo | `700` → **Retirar** | "Saldo insuficiente"; saldo **$650.00**; historial igual | ✅ Mensaje «Saldo insuficiente. Saldo disponible: $650.00»; saldo e historial sin cambios | `capturas/p3_saldo_insuficiente.png` |
| P4 | Importe inválido | `abc` → **Depositar** | "Importe inválido"; saldo **$650.00**; historial igual | ✅ Mensaje «Importe inválido…»; saldo $650.00 e historial sin cambios | `capturas/p4_importe_invalido.png` |
| P5 | Persistencia | Cerrar, volver a abrir, buscar `0001` | Kevin Blas, **$650.00**, mismo historial | ✅ Al reabrir y buscar 0001: Kevin Blas, $650.00, mismo historial | `capturas/p5_persistencia.png` |
| P6 | Retirar todo | `650` → **Retirar** | Saldo **$0.00** | ✅ Saldo $0.00; movimiento Retiro $650.00 registrado | `capturas/p6_saldo_cero.png` |

Fecha de ejecución: 05/12/2026, de 15:42 a 15:45, empezando con la base de datos vacía.

## 2. Pruebas automáticas

Comando: `python -m unittest -v test_banco.py`

| Prueba | Qué comprueba |
|---|---|
| `test_pruebas_minimas` | P1 a P6 en orden, incluido el reinicio de la base de datos. |
| `test_nombre_incompleto` | Rechaza nombre vacío, de una palabra o con números. |
| `test_numeros_unicos_y_busqueda` | Números 0001, 0002; buscar con "2"; cuenta inexistente. |
| `test_decimales` | 0.10 + 0.20 = 0.30 y retirar 0.30 deja 0.00. |

Salida obtenida:
```
test_decimales ... ok
test_nombre_incompleto ... ok
test_numeros_unicos_y_busqueda ... ok
test_pruebas_minimas ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.097s

OK
```
