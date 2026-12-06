# Guía de Instalación y Ejecución — Sistema Bancario de Escritorio

Esta guía te lleva desde cero hasta la aplicación funcionando. Para aprender a usarla, consulta el [manual de usuario](Manual_de_Usuario.md).

## Requisitos previos

Necesitas **Python 3** (se recomienda 3.8 o superior) con soporte para interfaz gráfica (`tkinter`). También necesitas **Git** si vas a clonar el repositorio; si no, puedes descargarlo como ZIP.

La aplicación utiliza únicamente módulos de la biblioteca estándar de Python:

* **`tkinter` y `ttk`:** interfaz gráfica de escritorio.
* **`sqlite3`:** base de datos local y persistente.
* **`decimal`, `datetime`, `re`, `os` y `contextlib`:** validaciones, importes monetarios, fechas y manejo de transacciones.

**No necesitas instalar librerías externas con `pip`.**

---

## Verificación de tu equipo

Abre una terminal o símbolo del sistema y comprueba tu instalación:

```bash
python --version
```

*(Si en tu sistema el comando es `python3` o `py`, úsalo en lugar de `python` en toda esta guía).*

Para comprobar que `tkinter` está disponible:

```bash
python -m tkinter
```

Si se abre una pequeña ventana de prueba de Tkinter, tu entorno gráfico está listo.

---

## Obtención del proyecto

### Opción A: clonar con Git

```bash
git clone https://github.com/JanLRG/sistema-banco.git
cd sistema-banco
```

### Opción B: descargar como ZIP

En la página del repositorio en GitHub, usa **Code → Download ZIP**, descomprime el archivo y abre una terminal dentro de la carpeta `sistema-banco`.

### Estructura de carpetas

Verifica que tengas esta estructura:

```text
sistema-banco/
├── src/
│   └── banco_app.py
├── sql/
│   └── schema.sql
├── docs/
│   ├── guia_instalacion.md
│   ├── manual_usuario.md
│   ├── pruebas.md
│   └── evidencias/
├── .gitignore
└── README.md
```

---

## Ejecución de la aplicación

Desde la carpeta raíz del proyecto (`sistema-banco`), ejecuta:

```bash
python src/banco_app.py
```

Se abrirá la ventana **Sistema bancario** con el mensaje de estado **Listo para operar.**

---

## Base de datos y reinicio

### Creación automática de `banco.db`

No necesitas ejecutar scripts previos. Al iniciar, `DatabaseManager` crea el archivo `banco.db` junto al programa (`src/banco.db`) y genera las tablas `cuentas` y `movimientos` con su versión de esquema. El archivo [`sql/schema.sql`](../sql/schema.sql) documenta esa estructura como referencia.

### Reiniciar o limpiar los datos

Si quieres empezar con la base de datos vacía, o si aparece un aviso de que la base existente usa un esquema anterior:

1. Cierra por completo la ventana de la aplicación.
2. Elimina el archivo `src/banco.db`.
3. Vuelve a ejecutar `python src/banco_app.py` para generar una base nueva y limpia.

> Esto borra todas las cuentas y movimientos.

---

## Solución de problemas frecuentes

* **El sistema no reconoce `python`:** prueba con `python3` o `py`, o verifica que Python esté agregado al `PATH`.
* **Error relacionado con `tkinter`** (común en algunas distribuciones de Linux): instala el paquete de Tk para tu versión de Python, por ejemplo `sudo apt install python3-tk`.
* **`No such file or directory` al ejecutar:** asegúrate de estar en la carpeta raíz `sistema-banco`, donde se encuentra `src/`, o indica la ruta completa al archivo `.py`.
* **Aviso de "esquema anterior" al abrir:** elimina `src/banco.db` como se explica arriba.

---

## Siguiente paso

Para comprobar que todo funciona, sigue los casos de [pruebas](pruebas.md).
