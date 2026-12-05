"""
Sistema bancario con interfaz gráfica (Tkinter) y base de datos (SQLite).
Autor: Kevin Blas Hernandez

El programa está separado en tres clases:
  - BaseDatos : guarda y consulta cuentas y movimientos en SQLite.
  - Banco     : aplica las reglas bancarias (validaciones, saldo suficiente).
  - BancoApp  : la ventana; solo muestra datos y llama a Banco.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import re
from datetime import datetime


# =====================================================================
#  CLASE 1: ACCESO A DATOS
# =====================================================================
class BaseDatos:
    """Se encarga de todo lo que tiene que ver con SQLite."""

    def __init__(self, archivo="banco.db"):
        self.conexion = sqlite3.connect(archivo)
        self.conexion.execute("PRAGMA foreign_keys = ON")
        self.cursor = self.conexion.cursor()
        self.crear_tablas()

    def crear_tablas(self):
        """Crea las tablas si no existen (inicialización de la base de datos)."""
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cuentas(
                numero TEXT PRIMARY KEY,
                titular TEXT NOT NULL,
                saldo REAL NOT NULL DEFAULT 0 CHECK (saldo >= 0),
                fecha_apertura TEXT NOT NULL
            )
        """)
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS movimientos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                numero_cuenta TEXT NOT NULL REFERENCES cuentas(numero),
                tipo TEXT NOT NULL CHECK (tipo IN ('Apertura', 'Depósito', 'Retiro')),
                importe REAL NOT NULL,
                saldo_resultante REAL NOT NULL,
                fecha TEXT NOT NULL
            )
        """)
        self.conexion.commit()

    def siguiente_numero(self):
        """Genera un número de cuenta único: 0001, 0002, 0003..."""
        self.cursor.execute("SELECT MAX(CAST(numero AS INTEGER)) FROM cuentas")
        ultimo = self.cursor.fetchone()[0] or 0
        return f"{ultimo + 1:04d}"

    def insertar_cuenta(self, titular):
        """Guarda la cuenta nueva con saldo 0 y su movimiento de apertura (una transacción)."""
        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        with self.conexion:  # si algo falla, se deshace todo (rollback)
            numero = self.siguiente_numero()
            self.conexion.execute(
                "INSERT INTO cuentas VALUES (?, ?, 0, ?)", (numero, titular, fecha))
            self.conexion.execute(
                "INSERT INTO movimientos (numero_cuenta, tipo, importe, saldo_resultante, fecha) "
                "VALUES (?, 'Apertura', 0, 0, ?)", (numero, fecha))
        return numero

    def obtener_cuenta(self, numero):
        """Regresa (numero, titular, saldo, fecha_apertura) o None si no existe."""
        self.cursor.execute("SELECT * FROM cuentas WHERE numero=?", (numero,))
        return self.cursor.fetchone()

    def listar_cuentas(self):
        self.cursor.execute("SELECT numero, titular FROM cuentas ORDER BY numero")
        return self.cursor.fetchall()

    def guardar_movimiento(self, numero, tipo, importe, nuevo_saldo):
        """Actualiza el saldo y registra el movimiento en UNA MISMA transacción."""
        fecha = datetime.now().strftime("%d/%m/%Y %H:%M")
        with self.conexion:
            self.conexion.execute(
                "UPDATE cuentas SET saldo=? WHERE numero=?", (nuevo_saldo, numero))
            self.conexion.execute(
                "INSERT INTO movimientos (numero_cuenta, tipo, importe, saldo_resultante, fecha) "
                "VALUES (?, ?, ?, ?, ?)", (numero, tipo, importe, nuevo_saldo, fecha))

    def obtener_movimientos(self, numero):
        self.cursor.execute(
            "SELECT fecha, tipo, importe, saldo_resultante FROM movimientos "
            "WHERE numero_cuenta=? ORDER BY id", (numero,))
        return self.cursor.fetchall()

    def cerrar(self):
        self.conexion.close()


# =====================================================================
#  CLASE 2: REGLAS BANCARIAS
# =====================================================================
class Banco:
    """Valida los datos y aplica las reglas antes de tocar la base de datos.

    Si algo no es válido lanza ValueError con un mensaje claro para el usuario.
    """

    def __init__(self, base_datos):
        self.bd = base_datos

    def validar_nombre(self, nombre):
        nombre = " ".join(nombre.split())  # quita espacios de más
        if not nombre:
            raise ValueError("Escriba el nombre del titular.")
        if not re.fullmatch(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ ]+", nombre):
            raise ValueError("El nombre solo puede tener letras y espacios.")
        if len([p for p in nombre.split() if len(p) >= 2]) < 2:
            raise ValueError("Escriba el nombre completo (nombre y apellido).")
        return nombre

    def validar_importe(self, texto):
        texto = texto.strip().replace("$", "").replace(",", "")
        if not re.fullmatch(r"\d+(\.\d{1,2})?", texto):
            raise ValueError("Importe inválido. Use un número positivo con máximo dos decimales.")
        importe = round(float(texto), 2)
        if importe <= 0:
            raise ValueError("El importe debe ser mayor que $0.00.")
        return importe

    def buscar_cuenta(self, numero):
        numero = numero.strip()
        if numero.isdigit():
            numero = f"{int(numero):04d}"  # acepta 1, 01 o 0001
        cuenta = self.bd.obtener_cuenta(numero)
        if cuenta is None:
            raise ValueError(f"No existe la cuenta número {numero}.")
        return cuenta

    def abrir_cuenta(self, nombre):
        titular = self.validar_nombre(nombre)
        return self.bd.insertar_cuenta(titular)

    def depositar(self, numero, texto_importe):
        importe = self.validar_importe(texto_importe)
        cuenta = self.buscar_cuenta(numero)
        nuevo_saldo = round(cuenta[2] + importe, 2)
        self.bd.guardar_movimiento(cuenta[0], "Depósito", importe, nuevo_saldo)
        return importe

    def retirar(self, numero, texto_importe):
        importe = self.validar_importe(texto_importe)
        cuenta = self.buscar_cuenta(numero)
        if importe > cuenta[2]:
            raise ValueError(f"Saldo insuficiente. Saldo disponible: ${cuenta[2]:,.2f}")
        nuevo_saldo = round(cuenta[2] - importe, 2)  # retirar todo deja 0.00
        self.bd.guardar_movimiento(cuenta[0], "Retiro", importe, nuevo_saldo)
        return importe

    def historial(self, numero):
        cuenta = self.buscar_cuenta(numero)
        return self.bd.obtener_movimientos(cuenta[0])


# =====================================================================
#  CLASE 3: INTERFAZ GRÁFICA
# =====================================================================
class BancoApp:
    def __init__(self, ventana, banco):
        self.ventana = ventana
        self.banco = banco
        self.cuenta_actual = None  # número de la cuenta seleccionada

        self.ventana.title("Sistema bancario")
        self.ventana.geometry("780x560")
        self.ventana.config(bg="#EEF2F7")
        self.ventana.protocol("WM_DELETE_WINDOW", self.salir)

        tk.Label(ventana, text="Operaciones bancarias", font=("Arial", 18, "bold"),
                 bg="#EEF2F7", fg="#1F2D3D").pack(anchor="w", padx=20, pady=10)

        # ---------- Abrir cuenta y consultar cuenta ----------
        frame_superior = tk.Frame(ventana, bg="#EEF2F7")
        frame_superior.pack(fill="x", padx=20)

        frame_abrir = tk.LabelFrame(frame_superior, text="Abrir cuenta", font=("Arial", 12, "bold"),
                                    bg="white", padx=10, pady=8)
        frame_abrir.pack(side="left", fill="both", expand=True, padx=(0, 5))
        tk.Label(frame_abrir, text="Nombre del titular", bg="white").pack(anchor="w")
        self.entrada_titular = tk.Entry(frame_abrir, width=35)
        self.entrada_titular.pack(anchor="w", pady=4)
        tk.Button(frame_abrir, text="Crear cuenta", bg="#1F4E96", fg="white", width=14,
                  command=self.crear_cuenta).pack(anchor="w", pady=4)

        frame_consultar = tk.LabelFrame(frame_superior, text="Consultar cuenta", font=("Arial", 12, "bold"),
                                        bg="white", padx=10, pady=8)
        frame_consultar.pack(side="left", fill="both", expand=True, padx=(5, 0))
        tk.Label(frame_consultar, text="Número de cuenta", bg="white").grid(row=0, column=0, sticky="w")
        self.combo_cuenta = ttk.Combobox(frame_consultar, width=25, postcommand=self.llenar_lista)
        self.combo_cuenta.grid(row=1, column=0, pady=4)
        self.combo_cuenta.bind("<<ComboboxSelected>>", lambda e: self.buscar())
        tk.Button(frame_consultar, text="Buscar", width=10, command=self.buscar).grid(row=1, column=1, padx=6)
        self.etiqueta_titular = tk.Label(frame_consultar, text="Titular: —", font=("Arial", 11, "bold"), bg="white")
        self.etiqueta_titular.grid(row=2, column=0, columnspan=2, sticky="w", pady=4)

        # ---------- Saldo, importe y botones ----------
        frame_operacion = tk.Frame(ventana, bg="white", padx=10, pady=10, relief="groove", bd=1)
        frame_operacion.pack(fill="x", padx=20, pady=10)

        tk.Label(frame_operacion, text="Saldo disponible", bg="white").grid(row=0, column=0, sticky="w")
        self.etiqueta_saldo = tk.Label(frame_operacion, text="$0.00", font=("Arial", 20, "bold"), bg="white")
        self.etiqueta_saldo.grid(row=1, column=0, sticky="w", padx=(0, 50))

        tk.Label(frame_operacion, text="Importe (MXN)", bg="white").grid(row=0, column=1, sticky="w")
        self.entrada_importe = tk.Entry(frame_operacion, width=22)
        self.entrada_importe.grid(row=1, column=1)

        tk.Button(frame_operacion, text="Depositar", bg="#1F4E96", fg="white", width=11,
                  command=self.depositar).grid(row=1, column=2, padx=8)
        tk.Button(frame_operacion, text="Retirar", width=11,
                  command=self.retirar).grid(row=1, column=3)

        # ---------- Historial ----------
        tk.Label(ventana, text="Historial de movimientos", font=("Arial", 12, "bold"),
                 bg="#EEF2F7").pack(anchor="w", padx=20)

        claves = ["fecha", "operacion", "importe", "saldo"]
        self.tabla = ttk.Treeview(ventana, columns=claves, show="headings", height=8)
        encabezados = ["Fecha y hora", "Operación", "Importe (MXN)", "Saldo (MXN)"]
        for clave, enc in zip(claves, encabezados):
            self.tabla.heading(clave, text=enc)
            self.tabla.column(clave, width=170)
        self.tabla.pack(padx=20, pady=5, fill="both", expand=True)

        # ---------- Mensaje de la última operación ----------
        self.etiqueta_estado = tk.Label(ventana, text="Listo.", bg="#EEF2F7", fg="#2E7D32")
        self.etiqueta_estado.pack(anchor="w", padx=20, pady=(0, 8))

    # ------------------------- acciones de los botones -------------------------
    def crear_cuenta(self):
        try:
            numero = self.banco.abrir_cuenta(self.entrada_titular.get())
        except ValueError as error:
            return self.mostrar_error(str(error))
        self.entrada_titular.delete(0, tk.END)
        self.cargar_cuenta(numero)
        self.mostrar_exito(f"Cuenta {numero} creada con saldo $0.00.")

    def buscar(self):
        numero = self.combo_cuenta.get().split(" ")[0]  # la lista muestra "0001 - Ana López"
        if not numero:
            return messagebox.showwarning("Buscar", "Ingrese el número de cuenta")
        try:
            cuenta = self.banco.buscar_cuenta(numero)
        except ValueError as error:
            self.limpiar()
            return self.mostrar_error(str(error))
        self.cargar_cuenta(cuenta[0])
        self.mostrar_exito(f"Cuenta {cuenta[0]} cargada.")

    def depositar(self):
        self.hacer_operacion(self.banco.depositar, "depósito")

    def retirar(self):
        self.hacer_operacion(self.banco.retirar, "retiro")

    def hacer_operacion(self, operacion, nombre):
        if self.cuenta_actual is None:
            return messagebox.showwarning("Aviso", "Primero cree o busque una cuenta")
        try:
            importe = operacion(self.cuenta_actual, self.entrada_importe.get())
        except ValueError as error:
            return self.mostrar_error(str(error))  # saldo e historial no cambian
        except sqlite3.Error as error:
            return self.mostrar_error(f"Error en la base de datos: {error}")
        self.entrada_importe.delete(0, tk.END)
        self.cargar_cuenta(self.cuenta_actual)
        self.mostrar_exito(f"Última operación: {nombre} de ${importe:,.2f} registrado correctamente.")

    # ------------------------- mostrar información -------------------------
    def cargar_cuenta(self, numero):
        cuenta = self.banco.buscar_cuenta(numero)
        self.cuenta_actual = cuenta[0]
        self.combo_cuenta.set(cuenta[0])
        self.etiqueta_titular.config(text=f"Titular: {cuenta[1]}")
        self.etiqueta_saldo.config(text=f"${cuenta[2]:,.2f}")
        self.tabla.delete(*self.tabla.get_children())
        for fecha, tipo, importe, saldo in self.banco.historial(cuenta[0]):
            self.tabla.insert("", tk.END, values=(fecha, tipo, f"${importe:,.2f}", f"${saldo:,.2f}"))

    def llenar_lista(self):
        self.combo_cuenta["values"] = [f"{num} - {tit}" for num, tit in self.banco.bd.listar_cuentas()]

    def limpiar(self):
        self.cuenta_actual = None
        self.etiqueta_titular.config(text="Titular: —")
        self.etiqueta_saldo.config(text="$0.00")
        self.tabla.delete(*self.tabla.get_children())

    def mostrar_exito(self, texto):
        self.etiqueta_estado.config(text=texto, fg="#2E7D32")

    def mostrar_error(self, texto):
        self.etiqueta_estado.config(text=texto, fg="#C62828")
        messagebox.showerror("Error", texto)

    def salir(self):
        if messagebox.askyesno("Salir", "¿Cerrar programa?"):
            self.banco.bd.cerrar()
            self.ventana.destroy()


if __name__ == "__main__":
    ventana = tk.Tk()
    app = BancoApp(ventana, Banco(BaseDatos("banco.db")))
    ventana.mainloop()
