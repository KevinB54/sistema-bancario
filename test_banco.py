"""
Pruebas automáticas.  Ejecutar:  python -m unittest -v test_banco.py
Usan una base de datos temporal, no modifican banco.db.
"""

import os
import tempfile
import unittest

from Banco_con_Interfaz import BaseDatos, Banco


class PruebasBanco(unittest.TestCase):
    def setUp(self):
        archivo, self.ruta = tempfile.mkstemp(suffix=".db")
        os.close(archivo)
        self.bd = BaseDatos(self.ruta)
        self.banco = Banco(self.bd)

    def tearDown(self):
        self.bd.cerrar()
        os.remove(self.ruta)

    def saldo(self, numero):
        return self.banco.buscar_cuenta(numero)[2]

    def test_pruebas_minimas(self):
        # P1. Abrir cuenta -> inicia en 0.00
        numero = self.banco.abrir_cuenta("Ana López")
        self.assertEqual(numero, "0001")
        self.assertEqual(self.saldo(numero), 0.00)

        # P2. Depositar 1000 y retirar 350 -> 650
        self.banco.depositar(numero, "1000.00")
        self.banco.retirar(numero, "350.00")
        self.assertEqual(self.saldo(numero), 650.00)
        historial = self.banco.historial(numero)

        # P3. Retirar 700 -> rechazado, saldo e historial iguales
        with self.assertRaises(ValueError):
            self.banco.retirar(numero, "700.00")
        self.assertEqual(self.saldo(numero), 650.00)
        self.assertEqual(self.banco.historial(numero), historial)

        # P4. Depositar importes inválidos -> rechazados, nada cambia
        for invalido in ["abc", "-50", "0", "10.555", ""]:
            with self.assertRaises(ValueError):
                self.banco.depositar(numero, invalido)
        self.assertEqual(self.saldo(numero), 650.00)
        self.assertEqual(self.banco.historial(numero), historial)

        # P5. Reiniciar (cerrar y abrir la base de datos) -> los datos siguen
        self.bd.cerrar()
        self.bd = BaseDatos(self.ruta)
        self.banco = Banco(self.bd)
        self.assertEqual(self.saldo(numero), 650.00)
        self.assertEqual(self.banco.historial(numero), historial)

        # P6. Retirar exactamente 650 -> saldo 0.00
        self.banco.retirar(numero, "650.00")
        self.assertEqual(self.saldo(numero), 0.00)

    def test_nombre_incompleto(self):
        for nombre in ["", "   ", "Ana", "Ana 123"]:
            with self.assertRaises(ValueError):
                self.banco.abrir_cuenta(nombre)

    def test_numeros_unicos_y_busqueda(self):
        self.assertEqual(self.banco.abrir_cuenta("Ana López"), "0001")
        self.assertEqual(self.banco.abrir_cuenta("Luis Pérez"), "0002")
        self.assertEqual(self.banco.buscar_cuenta("2")[1], "Luis Pérez")
        with self.assertRaises(ValueError):
            self.banco.buscar_cuenta("9999")

    def test_decimales(self):
        numero = self.banco.abrir_cuenta("Ana López")
        self.banco.depositar(numero, "0.10")
        self.banco.depositar(numero, "0.20")
        self.assertEqual(self.saldo(numero), 0.30)
        self.banco.retirar(numero, "0.30")
        self.assertEqual(self.saldo(numero), 0.00)


if __name__ == "__main__":
    unittest.main(verbosity=2)
