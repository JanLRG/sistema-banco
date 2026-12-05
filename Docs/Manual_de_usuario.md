# Manual de Usuario — Sistema Bancario de Escritorio

## Propósito del sistema

Esta aplicación de escritorio permite administrar cuentas bancarias ficticias desde una interfaz gráfica con Tkinter y conservar la información en una base de datos SQLite (`banco.db`). Desde la ventana principal puedes abrir cuentas, consultarlas por número, realizar depósitos y retiros, y revisar el historial de movimientos.

---

## Organización de la ventana

Al ejecutar el programa, la ventana **Sistema bancario** (`Operaciones bancarias`) reúne las funciones principales en distintas secciones:

* **Abrir cuenta:** formulario para capturar el nombre del titular y registrar una cuenta nueva.
* **Consultar cuenta:** campo y botón para buscar una cuenta por número y mostrar el nombre del titular.
* **Saldo y operaciones:** indicador de **Saldo disponible** y controles de **Importe (MXN)** con los botones **Depositar** y **Retirar**.
* **Historial de movimientos:** tabla con columnas para **Fecha y hora**, **Operación**, **Importe (MXN)** y **Saldo (MXN)**.
* **Barra de estado:** línea inferior que indica el resultado de la última acción en verde (éxito) o en rojo (error o rechazo).

---

## Apertura de cuentas

### Registro de un nuevo titular

Para dar de alta una cuenta, ingresa el nombre completo en el campo **Nombre del titular** (por ejemplo, `Ana López`) y haz clic en **Crear cuenta** o presiona `Enter`.

El sistema genera un número de cuenta único de cuatro dígitos (como `0001`), fija el saldo inicial en `$0.00`, carga la cuenta en pantalla y muestra un mensaje de confirmación.

### Criterios del nombre

* El campo no puede quedar vacío.
* Debe incluir al menos dos palabras (como nombre y apellido) formadas por letras; admite caracteres como acentos, apóstrofes, guiones o puntos en casos como `O'Brien`, `Mary-Jane` o `Jr.`.
* No acepta números ni símbolos no permitidos, y tiene un límite de 80 caracteres.

---

## Consulta de cuentas

### Búsqueda por número

En la sección **Consultar cuenta**, escribe el número en **Número de cuenta** y haz clic en **Buscar** o presiona `Enter`. Si escribes dígitos sin ceros iniciales (por ejemplo `1` en lugar de `0001`), el sistema ajusta números de hasta cuatro dígitos con ceros a la izquierda.

### Visualización de datos

Cuando la cuenta existe, se actualizan el **Titular**, el **Saldo disponible** y la tabla del **Historial de movimientos**. Si el número no corresponde a ninguna cuenta registrada, aparece un aviso de error y se limpia la información mostrada en pantalla.

---

## Depósitos y retiros

### Registro de operaciones

Antes de operar, asegúrate de tener una cuenta creada o consultada en pantalla. Si no hay cuenta activa, el programa muestra una advertencia para que primero abras o busques una.

Escribe el monto en **Importe (MXN)** y elige **Depositar** (o presiona `Enter` en el campo de importe) para sumar al saldo, o **Retirar** para restar.

### Formatos admitidos

* Cantidades positivas con hasta dos decimales.
* Con o sin signo `$` y con o sin comas de miles (por ejemplo: `1000`, `1,000.00`, `$350.50` o `650`).

### Efecto en el saldo

Cada operación válida actualiza el saldo disponible y agrega una fila al historial de movimientos. Retirar exactamente el total del saldo disponible deja el saldo en `$0.00`.

---

## Validaciones y mensajes de rechazo

Cuando una operación no cumple con las reglas del sistema, se muestra un mensaje de error y la barra de estado cambia a rojo **sin modificar el saldo ni el historial**:

* **Importe inválido:** ocurre si el campo está vacío, el monto es cero o negativo, supera los dos decimales, rebasa el límite máximo permitido o contiene caracteres no válidos.
* **Fondos insuficientes:** sucede al intentar retirar un importe mayor al saldo disponible.
* **Cuenta inexistente:** aparece al buscar o intentar operar sobre un número de cuenta que no existe en la base de datos.

---

## Persistencia de la información

Cada operación válida guarda el cambio de saldo y el registro del movimiento dentro de una misma transacción en SQLite (`banco.db`). Si cierras la aplicación y vuelves a abrirla, al consultar una cuenta verás conservados su saldo actual y su historial completo.