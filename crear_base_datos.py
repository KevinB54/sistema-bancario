"""
Inicializa la base de datos banco.db.

    python crear_base_datos.py          -> crea las tablas vacías
    python crear_base_datos.py demo     -> borra todo y carga cuentas ficticias
"""

import os
import sys

from Banco_con_Interfaz import BaseDatos, Banco

if len(sys.argv) > 1 and sys.argv[1] == "demo" and os.path.exists("banco.db"):
    os.remove("banco.db")

bd = BaseDatos("banco.db")
print("Tablas creadas en banco.db")

if len(sys.argv) > 1 and sys.argv[1] == "demo":
    banco = Banco(bd)
    ejemplos = [
        ("Ana López", "1000", "350"),
        ("Carlos Méndez Ruiz", "2500", "800"),
        ("María Fernanda Torres", "5000", None),
    ]
    for nombre, deposito, retiro in ejemplos:
        numero = banco.abrir_cuenta(nombre)
        banco.depositar(numero, deposito)
        if retiro:
            banco.retirar(numero, retiro)
        cuenta = banco.buscar_cuenta(numero)
        print(f"  Cuenta {cuenta[0]}  {cuenta[1]:<24} saldo ${cuenta[2]:,.2f}")

bd.cerrar()
