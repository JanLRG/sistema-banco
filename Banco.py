import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from decimal import Decimal, InvalidOperation
import tkinter as tk
from tkinter import ttk, messagebox

# --- Tipos de movimiento permitidos (coinciden con el CHECK de la tabla) ---
DEPOSITO = "Depósito"
RETIRO = "Retiro"

# --- Base de datos ---
# Versión del esquema; se guarda en PRAGMA user_version para detectar bases antiguas.
VERSION_ESQUEMA = 2
# banco.db se crea junto a este archivo, sin importar desde dónde se ejecute.
RUTA_BD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "banco.db")

# --- Límites y formatos ---
IMPORTE_MAXIMO = Decimal("999999999.99")
FORMATO_FECHA_BD = "%Y-%m-%d %H:%M:%S"  # como se guarda en SQLite
FORMATO_FECHA_UI = "%d/%m/%Y %H:%M"     # como se muestra al usuario

# Importe válido: "$" opcional, enteros con o sin comas de miles
# (1000, 1,000) y parte decimal opcional (.50). El signo "-" no entra aquí.
PATRON_IMPORTE = re.compile(r"^\$?\s*(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?$")
# Palabra de un nombre: solo letras (con acentos), permitiendo ', . o - entre
# letras (O'Brien, Mary-Jane) y un punto final (Jr.). No acepta dígitos ni "_".
PATRON_PALABRA_NOMBRE = re.compile(r"[^\W\d_]+(?:['.\-][^\W\d_]+)*\.?")


class BancoError(Exception):
    """Error de negocio o de base de datos con un mensaje apto para el usuario."""


def centavos_a_decimal(centavos: int) -> Decimal:
    """Convierte un entero en centavos a Decimal con 2 decimales."""
    return Decimal(centavos).scaleb(-2).quantize(Decimal("0.01"))


def decimal_a_centavos(importe: Decimal) -> int:
    """Convierte un Decimal en pesos a un entero en centavos."""
    return int(importe.scaleb(2).to_integral_value())


class DatabaseManager:
    """Capa de acceso a datos.

    Crea el esquema de SQLite y ejecuta consultas parametrizadas. Cada
    operación corre dentro de una transacción que se confirma o se revierte.
    """

    def __init__(self, db_path: str = RUTA_BD):
        """Guarda la ruta de la base de datos y la inicializa."""
        self.db_path = db_path
        self.init_db()

    @contextmanager
    def conexion(self):
        """Abre una conexión como contexto transaccional.

        Hace commit si el bloque termina bien y rollback si ocurre un error.
        Los errores de SQLite se convierten en BancoError.
        """
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute("PRAGMA foreign_keys = ON;")
            yield conn
            conn.commit()
        except sqlite3.Error as e:
            conn.rollback()
            raise BancoError(f"Error de base de datos: {e}") from e
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self):
        """Crea las tablas `cuentas` y `movimientos` si no existen.

        Verifica la versión del esquema y avisa si la base existente es antigua.
        """
        with self.conexion() as conn:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            existe = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'cuentas'"
            ).fetchone()
            if existe and version != VERSION_ESQUEMA:
                raise BancoError(
                    "La base de datos existente usa un esquema anterior.\n"
                    f"Elimina el archivo '{os.path.basename(self.db_path)}' y vuelve a ejecutar."
                )

            conn.execute("""
                CREATE TABLE IF NOT EXISTS cuentas (
                    numero_cuenta  TEXT PRIMARY KEY,
                    titular        TEXT NOT NULL CHECK (length(trim(titular)) > 0),
                    saldo_centavos INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0)
                )
            """)
            conn.execute(f"""
                CREATE TABLE IF NOT EXISTS movimientos (
                    id                        INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero_cuenta             TEXT NOT NULL,
                    tipo                      TEXT NOT NULL CHECK (tipo IN ('{DEPOSITO}', '{RETIRO}')),
                    importe_centavos          INTEGER NOT NULL CHECK (importe_centavos > 0),
                    saldo_resultante_centavos INTEGER NOT NULL CHECK (saldo_resultante_centavos >= 0),
                    fecha_hora                TEXT NOT NULL,
                    FOREIGN KEY (numero_cuenta) REFERENCES cuentas (numero_cuenta)
                )
            """)
            conn.execute(f"PRAGMA user_version = {VERSION_ESQUEMA}")

    def crear_cuenta(self, titular: str) -> str:
        """Inserta una cuenta con saldo 0 y devuelve su número de 4 dígitos."""
        with self.conexion() as conn:
            # Número único: el máximo actual + 1 (la primera cuenta es 1).
            siguiente = conn.execute(
                "SELECT COALESCE(MAX(CAST(numero_cuenta AS INTEGER)), 0) + 1 FROM cuentas"
            ).fetchone()[0]
            numero_cuenta = f"{siguiente:04d}"  # formato de 4 dígitos: 0001
            conn.execute(
                "INSERT INTO cuentas (numero_cuenta, titular, saldo_centavos) VALUES (?, ?, 0)",
                (numero_cuenta, titular),
            )
        return numero_cuenta

    def obtener_cuenta(self, numero_cuenta: str):
        """Devuelve (numero_cuenta, titular, saldo_centavos) o None si no existe."""
        with self.conexion() as conn:
            return conn.execute(
                "SELECT numero_cuenta, titular, saldo_centavos FROM cuentas WHERE numero_cuenta = ?",
                (numero_cuenta,),
            ).fetchone()

    def aplicar_movimiento(
        self, numero_cuenta: str, tipo: str, importe_centavos: int, fecha_hora: str
    ):
        """Actualiza el saldo y registra el movimiento en una misma transacción.

        El UPDATE solo se aplica si el saldo resultante no queda negativo.

        Returns:
            El nuevo saldo en centavos, o None si la operación fue rechazada
            (en ese caso no se modifica el saldo ni el historial).
        """
        if tipo not in (DEPOSITO, RETIRO):
            raise BancoError(f"Tipo de operación desconocido: {tipo}")

        # Un depósito suma al saldo y un retiro resta.
        delta = importe_centavos if tipo == DEPOSITO else -importe_centavos

        # Todo ocurre en una sola transacción: si algo falla, conexion() hace
        # rollback y ni el saldo ni el historial cambian.
        with self.conexion() as conn:
            # La condición "saldo + delta >= 0" evita saldos negativos dentro
            # de la propia consulta, sin una lectura previa que pueda quedar vieja.
            cursor = conn.execute(
                """UPDATE cuentas
                   SET saldo_centavos = saldo_centavos + ?
                   WHERE numero_cuenta = ? AND saldo_centavos + ? >= 0""",
                (delta, numero_cuenta, delta),
            )
            if cursor.rowcount == 0:
                # Ninguna fila cambió (fondos insuficientes o cuenta inexistente):
                # operación rechazada, no se registra movimiento.
                return None

            nuevo_saldo = conn.execute(
                "SELECT saldo_centavos FROM cuentas WHERE numero_cuenta = ?",
                (numero_cuenta,),
            ).fetchone()[0]

            # Registro del movimiento junto con el saldo resultante (auditoría).
            conn.execute(
                """INSERT INTO movimientos
                   (numero_cuenta, tipo, importe_centavos, saldo_resultante_centavos, fecha_hora)
                   VALUES (?, ?, ?, ?, ?)""",
                (numero_cuenta, tipo, importe_centavos, nuevo_saldo, fecha_hora),
            )
            return nuevo_saldo

    def obtener_historial(self, numero_cuenta: str):
        """Devuelve los movimientos de la cuenta en orden cronológico."""
        with self.conexion() as conn:
            return conn.execute(
                """SELECT fecha_hora, tipo, importe_centavos, saldo_resultante_centavos
                   FROM movimientos
                   WHERE numero_cuenta = ?
                   ORDER BY id ASC""",
                (numero_cuenta,),
            ).fetchall()


class BancoService:
    """Capa de reglas bancarias.

    Valida los datos de entrada, busca cuentas y ejecuta depósitos y retiros
    delegando el guardado en DatabaseManager.
    """

    def __init__(self, db_manager: DatabaseManager):
        """Recibe el gestor de base de datos que usará para persistir."""
        self.db = db_manager

    @staticmethod
    def validar_titular(nombre_titular: str) -> str:
        """Valida que el nombre sea completo (al menos 2 palabras, solo letras).

        Returns:
            El nombre normalizado sin espacios repetidos.

        Raises:
            BancoError: si está vacío, es muy largo o es incompleto.
        """
        nombre = " ".join(nombre_titular.split())  # quita espacios repetidos
        if not nombre:
            raise BancoError("El nombre del titular no puede estar vacío.")
        palabras = nombre.split(" ")
        if len(nombre) > 80 or len(palabras) < 2 or not all(
            PATRON_PALABRA_NOMBRE.fullmatch(p) for p in palabras
        ):
            raise BancoError(
                "Escribe el nombre completo del titular (nombre y apellido, solo letras)."
            )
        return nombre

    @staticmethod
    def validar_importe(texto_importe: str) -> Decimal:
        """Convierte el texto a Decimal y valida que sea un importe permitido.

        Acepta `$` y comas de miles. Debe ser mayor a cero, con máximo
        2 decimales y no exceder IMPORTE_MAXIMO.

        Raises:
            BancoError: con un mensaje claro según el tipo de error.
        """
        texto = texto_importe.strip()
        if not texto:
            raise BancoError("Ingresa un importe.")
        # 1) Formato: solo dígitos, "$", comas de miles y punto decimal.
        if not PATRON_IMPORTE.match(texto):
            if re.match(r"^-\s*\d", texto):
                raise BancoError("El importe debe ser mayor a cero.")
            raise BancoError("Ingresa un número válido (ej. 100.50).")

        # 2) Conversión a Decimal (nunca float) quitando "$" y comas.
        try:
            importe = Decimal(texto.replace("$", "").replace(",", "").strip())
        except InvalidOperation as e:
            raise BancoError("Ingresa un número válido (ej. 100.50).") from e

        if importe.is_nan() or importe.is_infinite():
            raise BancoError("Ingresa un número válido (ej. 100.50).")

        # 3) Máximo 2 decimales (exponente menor a -2 = más de 2 decimales).
        if importe.as_tuple().exponent < -2:
            raise BancoError("El importe no puede tener más de 2 decimales.")

        # 4) Rango: mayor a cero y no mayor al máximo permitido.
        importe = importe.quantize(Decimal("0.01"))
        if importe <= Decimal("0.00"):
            raise BancoError("El importe debe ser mayor a cero.")
        if importe > IMPORTE_MAXIMO:
            raise BancoError(f"El importe no puede exceder ${IMPORTE_MAXIMO:,.2f}.")
        return importe

    @staticmethod
    def normalizar_numero_cuenta(texto: str) -> str:
        """Limpia el número de cuenta y lo rellena a 4 dígitos si es numérico."""
        numero = texto.strip()
        if not numero:
            raise BancoError("Ingresa un número de cuenta.")
        if numero.isdigit() and len(numero) <= 4:
            numero = numero.zfill(4)
        return numero

    def abrir_cuenta(self, nombre_titular: str) -> str:
        """Valida el titular, crea la cuenta y devuelve su número."""
        titular = self.validar_titular(nombre_titular)
        return self.db.crear_cuenta(titular)

    def buscar_cuenta(self, numero_cuenta: str) -> dict:
        """Busca una cuenta por número.

        Returns:
            Diccionario con numero_cuenta, titular y saldo (Decimal).

        Raises:
            BancoError: si la cuenta no existe.
        """
        numero = self.normalizar_numero_cuenta(numero_cuenta)
        datos = self.db.obtener_cuenta(numero)
        if not datos:
            raise BancoError(f"La cuenta '{numero}' no existe.")
        return {
            "numero_cuenta": datos[0],
            "titular": datos[1],
            "saldo": centavos_a_decimal(datos[2]),
        }

    def depositar(self, numero_cuenta: str, texto_importe: str) -> Decimal:
        """Registra un depósito y devuelve el nuevo saldo."""
        cuenta = self.buscar_cuenta(numero_cuenta)
        importe = self.validar_importe(texto_importe)

        nuevo_saldo = self.db.aplicar_movimiento(
            cuenta["numero_cuenta"], DEPOSITO, decimal_a_centavos(importe), self._ahora()
        )
        if nuevo_saldo is None:
            raise BancoError("No se pudo registrar el depósito.")
        return centavos_a_decimal(nuevo_saldo)

    def retirar(self, numero_cuenta: str, texto_importe: str) -> Decimal:
        """Registra un retiro y devuelve el nuevo saldo.

        Raises:
            BancoError: si los fondos son insuficientes (no cambia nada).
        """
        cuenta = self.buscar_cuenta(numero_cuenta)
        importe = self.validar_importe(texto_importe)

        nuevo_saldo = self.db.aplicar_movimiento(
            cuenta["numero_cuenta"], RETIRO, decimal_a_centavos(importe), self._ahora()
        )
        if nuevo_saldo is None:
            # Rechazado: se consulta el saldo actual solo para informarlo.
            saldo_actual = self.buscar_cuenta(cuenta["numero_cuenta"])["saldo"]
            raise BancoError(f"Fondos insuficientes. Saldo disponible: ${saldo_actual:,.2f}")
        return centavos_a_decimal(nuevo_saldo)

    def obtener_movimientos(self, numero_cuenta: str) -> list[dict]:
        """Devuelve el historial con fechas legibles e importes en Decimal."""
        movimientos = []
        for fecha, tipo, importe, saldo in self.db.obtener_historial(numero_cuenta):
            fecha_legible = datetime.strptime(fecha, FORMATO_FECHA_BD).strftime(FORMATO_FECHA_UI)
            movimientos.append({
                "fecha": fecha_legible,
                "tipo": tipo,
                "importe": centavos_a_decimal(importe),
                "saldo": centavos_a_decimal(saldo),
            })
        return movimientos

    @staticmethod
    def _ahora() -> str:
        """Fecha y hora actuales en el formato que guarda la base de datos."""
        return datetime.now().strftime(FORMATO_FECHA_BD)


class BancoGUI(tk.Tk):
    """Capa de interfaz gráfica con Tkinter.

    Solo recoge datos, llama a BancoService y muestra resultados o errores.
    No contiene reglas bancarias.
    """

    def __init__(self, banco_service: BancoService):
        """Crea la ventana principal y sus componentes."""
        super().__init__()
        self.banco = banco_service
        self.cuenta_actual = None

        self.title("Sistema bancario")
        self.geometry("820x640")
        self.configure(bg="#eef2f7")
        self.resizable(False, False)

        self.estilar_componentes()
        self.crear_widgets()

    def estilar_componentes(self):
        """Define el estilo visual de la tabla de historial."""
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#e1e8f0",
            foreground="#1e293b",
        )
        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=26,
            background="#ffffff",
            fieldbackground="#ffffff",
        )

    def crear_widgets(self):
        """Construye formularios, botones, saldo, historial y barra de estado."""
        tk.Label(
            self, text="Operaciones bancarias", font=("Segoe UI", 20, "bold"),
            bg="#eef2f7", fg="#0f172a"
        ).pack(anchor="w", padx=20, pady=(15, 10))

        frame_top = tk.Frame(self, bg="#eef2f7")
        frame_top.pack(fill="x", padx=20, pady=5)

        lf_abrir = tk.LabelFrame(
            frame_top, text=" Abrir cuenta ", font=("Segoe UI", 12, "bold"),
            bg="#ffffff", fg="#0f172a", bd=1, relief="solid"
        )
        lf_abrir.pack(side="left", fill="both", expand=True, padx=(0, 10), ipady=5)

        tk.Label(lf_abrir, text="Nombre del titular", font=("Segoe UI", 10),
                 bg="#ffffff").pack(anchor="w", padx=15, pady=(10, 2))
        self.ent_titular = ttk.Entry(lf_abrir, font=("Segoe UI", 10))
        self.ent_titular.pack(fill="x", padx=15, pady=(0, 10))
        self.ent_titular.bind("<Return>", lambda _e: self.ejecutar_crear_cuenta())

        tk.Button(
            lf_abrir, text="Crear cuenta", font=("Segoe UI", 10, "bold"),
            bg="#1d5296", fg="#ffffff", activebackground="#153d70", activeforeground="#ffffff",
            relief="flat", cursor="hand2", command=self.ejecutar_crear_cuenta
        ).pack(anchor="w", padx=15, pady=(0, 10), ipadx=10, ipady=3)

        lf_consultar = tk.LabelFrame(
            frame_top, text=" Consultar cuenta ", font=("Segoe UI", 12, "bold"),
            bg="#ffffff", fg="#0f172a", bd=1, relief="solid"
        )
        lf_consultar.pack(side="right", fill="both", expand=True, padx=(10, 0), ipady=5)

        tk.Label(lf_consultar, text="Número de cuenta", font=("Segoe UI", 10),
                 bg="#ffffff").pack(anchor="w", padx=15, pady=(10, 2))

        frame_buscar = tk.Frame(lf_consultar, bg="#ffffff")
        frame_buscar.pack(fill="x", padx=15, pady=(0, 10))

        self.ent_num_cuenta = ttk.Entry(frame_buscar, font=("Segoe UI", 10))
        self.ent_num_cuenta.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.ent_num_cuenta.bind("<Return>", lambda _e: self.ejecutar_buscar_cuenta())

        tk.Button(
            frame_buscar, text="Buscar", font=("Segoe UI", 10, "bold"),
            bg="#ffffff", fg="#0f172a", bd=1, relief="solid", cursor="hand2",
            command=self.ejecutar_buscar_cuenta
        ).pack(side="right", ipadx=15, ipady=2)

        self.lbl_nombre_titular = tk.Label(
            lf_consultar, text="Titular: ---", font=("Segoe UI", 12, "bold"),
            bg="#ffffff", fg="#0f172a"
        )
        self.lbl_nombre_titular.pack(anchor="w", padx=15, pady=(5, 10))

        lf_transacciones = tk.LabelFrame(self, bg="#ffffff", bd=1, relief="solid")
        lf_transacciones.pack(fill="x", padx=20, pady=10, ipady=5)

        frame_operaciones = tk.Frame(lf_transacciones, bg="#ffffff")
        frame_operaciones.pack(fill="x", padx=15, pady=10)

        frame_saldo = tk.Frame(frame_operaciones, bg="#ffffff")
        frame_saldo.pack(side="left", anchor="n")

        tk.Label(frame_saldo, text="Saldo disponible", font=("Segoe UI", 10),
                 bg="#ffffff", fg="#475569").pack(anchor="w")
        self.lbl_saldo = tk.Label(frame_saldo, text="$0.00", font=("Segoe UI", 22, "bold"),
                                  bg="#ffffff", fg="#0f172a")
        self.lbl_saldo.pack(anchor="w")

        frame_acciones = tk.Frame(frame_operaciones, bg="#ffffff")
        frame_acciones.pack(side="right", anchor="n")

        tk.Label(frame_acciones, text="Importe (MXN)", font=("Segoe UI", 10),
                 bg="#ffffff", fg="#475569").grid(row=0, column=0, sticky="w", columnspan=2)

        self.ent_importe = ttk.Entry(frame_acciones, font=("Segoe UI", 11), width=18)
        self.ent_importe.grid(row=1, column=0, padx=(0, 10), pady=4)
        self.ent_importe.bind("<Return>", lambda _e: self.ejecutar_deposito())

        tk.Button(
            frame_acciones, text="Depositar", font=("Segoe UI", 10, "bold"),
            bg="#1d5296", fg="#ffffff", activebackground="#153d70", activeforeground="#ffffff",
            relief="flat", cursor="hand2", command=self.ejecutar_deposito
        ).grid(row=1, column=1, padx=(0, 5), ipadx=10, ipady=3)

        tk.Button(
            frame_acciones, text="Retirar", font=("Segoe UI", 10, "bold"),
            bg="#ffffff", fg="#0f172a", bd=1, relief="solid", cursor="hand2",
            command=self.ejecutar_retiro
        ).grid(row=1, column=2, padx=5, ipadx=12, ipady=2)

        lf_historial = tk.LabelFrame(
            self, text=" Historial de movimientos ", font=("Segoe UI", 12, "bold"),
            bg="#ffffff", fg="#0f172a", bd=1, relief="solid"
        )
        lf_historial.pack(fill="both", expand=True, padx=20, pady=(5, 10))

        columnas = ("fecha", "operacion", "importe", "saldo")
        frame_tabla = tk.Frame(lf_historial, bg="#ffffff")
        frame_tabla.pack(fill="both", expand=True, padx=15, pady=10)

        self.tabla_historial = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=5)
        scroll = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla_historial.yview)
        self.tabla_historial.configure(yscrollcommand=scroll.set)

        self.tabla_historial.heading("fecha", text="Fecha y hora")
        self.tabla_historial.heading("operacion", text="Operación")
        self.tabla_historial.heading("importe", text="Importe (MXN)")
        self.tabla_historial.heading("saldo", text="Saldo (MXN)")

        self.tabla_historial.column("fecha", width=180, anchor="w")
        self.tabla_historial.column("operacion", width=150, anchor="w")
        self.tabla_historial.column("importe", width=180, anchor="w")
        self.tabla_historial.column("saldo", width=180, anchor="w")

        self.tabla_historial.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.lbl_estado = tk.Label(
            self, text="Listo para operar.", font=("Segoe UI", 9, "italic"),
            bg="#eef2f7", fg="#15803d", anchor="w"
        )
        self.lbl_estado.pack(fill="x", padx=20, pady=(0, 12))

    def set_estado(self, mensaje: str, es_error: bool = False):
        """Muestra un mensaje en la barra de estado (verde éxito, rojo error)."""
        color = "#b91c1c" if es_error else "#15803d"
        self.lbl_estado.config(text=mensaje, fg=color)

    def mostrar_error(self, titulo: str, error: Exception, prefijo: str = ""):
        """Muestra un error en la barra de estado y en un cuadro de diálogo."""
        mensaje = str(error) if isinstance(error, BancoError) else f"Error inesperado: {error}"
        self.set_estado(f"{prefijo}{mensaje}", es_error=True)
        messagebox.showerror(titulo, mensaje)

    def limpiar_cuenta(self):
        """Quita la cuenta cargada y reinicia titular, saldo e historial."""
        self.cuenta_actual = None
        self.lbl_nombre_titular.config(text="Titular: ---")
        self.lbl_saldo.config(text="$0.00")
        self.cargar_historial()

    def actualizar_ui_cuenta(self, datos_cuenta: dict):
        """Carga en pantalla los datos de una cuenta y refresca el historial."""
        self.cuenta_actual = datos_cuenta["numero_cuenta"]
        self.lbl_nombre_titular.config(text=f"Titular: {datos_cuenta['titular']}")
        self.lbl_saldo.config(text=f"${datos_cuenta['saldo']:,.2f}")
        self.ent_num_cuenta.delete(0, tk.END)
        self.ent_num_cuenta.insert(0, datos_cuenta["numero_cuenta"])
        self.cargar_historial()

    def cargar_historial(self):
        """Rellena la tabla con los movimientos de la cuenta actual."""
        for item in self.tabla_historial.get_children():
            self.tabla_historial.delete(item)

        if not self.cuenta_actual:
            return

        for mov in self.banco.obtener_movimientos(self.cuenta_actual):
            self.tabla_historial.insert(
                "", tk.END,
                values=(mov["fecha"], mov["tipo"], f"${mov['importe']:,.2f}", f"${mov['saldo']:,.2f}")
            )

    def ejecutar_crear_cuenta(self):
        """Controlador del botón 'Crear cuenta'."""
        try:
            num_cuenta = self.banco.abrir_cuenta(self.ent_titular.get())
            cuenta = self.banco.buscar_cuenta(num_cuenta)
            self.actualizar_ui_cuenta(cuenta)
            self.ent_titular.delete(0, tk.END)
            self.set_estado(f"Cuenta {num_cuenta} creada exitosamente con saldo inicial $0.00.")
            messagebox.showinfo("Éxito", f"Cuenta creada correctamente.\nNúmero de cuenta: {num_cuenta}")
        except Exception as e:
            self.mostrar_error("Error", e)

    def ejecutar_buscar_cuenta(self):
        """Controlador del botón 'Buscar'."""
        try:
            cuenta = self.banco.buscar_cuenta(self.ent_num_cuenta.get())
            self.actualizar_ui_cuenta(cuenta)
            self.set_estado(f"Cuenta {cuenta['numero_cuenta']} cargada correctamente.")
        except Exception as e:
            self.limpiar_cuenta()
            self.mostrar_error("Error", e)

    def _ejecutar_operacion(self, operacion, nombre: str, participio: str):
        """Ejecuta un depósito o retiro sobre la cuenta actual y actualiza la UI."""
        if not self.cuenta_actual:
            messagebox.showwarning("Atención", "Primero busca o abre una cuenta.")
            return
        try:
            operacion(self.cuenta_actual, self.ent_importe.get())
            self.actualizar_ui_cuenta(self.banco.buscar_cuenta(self.cuenta_actual))
            self.ent_importe.delete(0, tk.END)
            self.set_estado(f"Última operación: {nombre} registrado correctamente.")
        except Exception as e:
            self.mostrar_error("Operación rechazada", e, prefijo=f"{participio.capitalize()}: ")

    def ejecutar_deposito(self):
        """Controlador del botón 'Depositar'."""
        self._ejecutar_operacion(self.banco.depositar, "depósito", "depósito rechazado")

    def ejecutar_retiro(self):
        """Controlador del botón 'Retirar'."""
        self._ejecutar_operacion(self.banco.retirar, "retiro", "retiro rechazado")


def main():
    """Punto de entrada: inicializa la base de datos y abre la ventana."""
    try:
        db = DatabaseManager()
    except BancoError as e:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror("No se pudo iniciar", str(e))
        raiz.destroy()
        return

    app = BancoGUI(BancoService(db))
    app.mainloop()


if __name__ == "__main__":
    main()