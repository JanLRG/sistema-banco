# Guía de Instalación y Ejecución — Sistema Bancario de Escritorio

## Requisitos previos

### Entorno y herramientas

Para ejecutar el sistema en tu equipo necesitas tener instalado **Python 3** (se recomienda Python 3.8 o superior) con soporte para interfaz gráfica.

La aplicación utiliza únicamente módulos de la biblioteca estándar de Python:

* **`tkinter` y `ttk`:** para la interfaz gráfica de escritorio.
* **`sqlite3`:** para la base de datos local y persistente.
* **`decimal`, `datetime`, `re`, `os` y `contextlib`:** para validaciones, importes monetarios, fechas y manejo de transacciones.

No necesitas instalar librerías externas mediante `pip`.

---

## Verificación de tu equipo

### Comprobar Python y `tkinter`

Abre una terminal o símbolo del sistema y ejecuta los siguientes comandos para verificar tu instalación:

```bash
python --version
```

*(Si en tu sistema el comando es `python3`, usa `python3 --version`).*

Para comprobar que `tkinter` está disponible en tu instalación de Python, ejecuta:

```bash
python -m tkinter
```

Si se abre una pequeña ventana de prueba de Tkinter, tu entorno gráfico está listo.

---

## Obtención del proyecto

### Clonar desde GitHub

Si vas a descargar el repositorio desde GitHub, clónalo en tu equipo y entra a la carpeta del proyecto:

```bash
git clone https://github.com/JanLRG/sistema-banco.git
cd sistema-banco
```

### Estructura de carpetas esperada

Organiza o verifica que tu carpeta de trabajo tenga esta estructura:

```text
sistema-banco/
├── src/
│   └── Banco.py
├── docs/
│   ├── manual_usuario.md
│   └── guia_instalacion.md
└── README.md
```

*(Si tu archivo en `src/` se llama `banco_app.py`, usa ese nombre en los comandos siguientes).*

---

## Ejecución de la aplicación

### Iniciar el programa

Desde la carpeta raíz del proyecto (`sistema-banco`), ejecuta el script principal:

```bash
python src/Banco.py
```

Al abrirse, se mostrará la ventana **Sistema bancario** con el mensaje de estado **Listo para operar.**

---

## Base de datos y reinicio

### Creación automática de `banco.db`

La base de datos SQLite no requiere scripts manuales previos para crearse. Al iniciar la aplicación, `DatabaseManager` crea automáticamente el archivo `banco.db` junto al script en `src/` (por ejemplo, `src/banco.db`) y genera las tablas `cuentas` y `movimientos` junto con su versión de esquema.

### Reiniciar o limpiar los datos

Si quieres empezar con la base de datos vacía o si aparece un aviso indicando que la base de datos existente usa un esquema anterior:

1. Cierra por completo la ventana de la aplicación.
2. Elimina el archivo `src/banco.db`.
3. Vuelve a ejecutar `python src/Banco.py` para generar una base nueva limpia.

---

## Solución de problemas frecuentes

### Error al abrir la ventana o módulo faltante

* Si el sistema indica que no reconoce `python`, prueba con `python3` o revisa que Python esté agregado al `PATH` del sistema.
* Si aparece un error relacionado con `tkinter` (común en algunas distribuciones de Linux), instala el paquete correspondiente de Tk para tu versión de Python (por ejemplo, `python3-tk`).

### Ruta del archivo al ejecutar

* Asegúrate de ejecutar el comando desde la carpeta donde se encuentra `src/` o de indicar la ruta completa hacia el archivo `.py`.