# Manual de Usuario — Sistema Bancario de Escritorio

## Propósito del sistema

Esta aplicación de escritorio permite administrar cuentas bancarias ficticias desde una interfaz gráfica con Tkinter y conservar la información en una base de datos SQLite (`banco.db`). Desde la ventana principal puedes abrir cuentas, consultarlas por número, realizar depósitos y retiros, y revisar el historial de movimientos.

Para instalar los requisitos y ejecutar la aplicación desde cero, consulta la [guía de instalación](guia_instalacion.md). Una vez instalada, se inicia desde la raíz del proyecto con:

```bash
python src/banco_app.py
```

> Todos los nombres, cuentas e importes de este manual son datos ficticios.

---

## Organización de la ventana

Al ejecutar el programa, la ventana **Sistema bancario** (*Operaciones bancarias*) reúne las funciones principales en distintas secciones:

| Sección | Descripción |
|---|---|
| **Abrir cuenta** | Formulario para capturar el nombre del titular y registrar una cuenta nueva. |
| **Consultar cuenta** | Campo y botón para buscar una cuenta por número y mostrar el nombre del titular. |
| **Saldo y operaciones** | Indicador de **Saldo disponible** y controles de **Importe (MXN)** con los botones **Depositar** y **Retirar**. |
| **Historial de movimientos** | Tabla con las columnas **Fecha y hora**, **Operación**, **Importe (MXN)** y **Saldo (MXN)**. |
| **Barra de estado** | Línea inferior que indica el resultado de la última acción: en **verde** si fue exitosa y en **rojo** si hubo un error o rechazo. |

---

## Apertura de cuentas

### Registro de un nuevo titular

1. En el campo **Nombre del titular**, escribe el nombre completo (por ejemplo, `Ana López`).
2. Haz clic en **Crear cuenta** o presiona `Enter`.

El sistema genera un número de cuenta único de cuatro dígitos (como `0001`), fija el saldo inicial en `$0.00`, carga la cuenta en pantalla y muestra un mensaje de confirmación con el número asignado. **Anota ese número**: lo necesitarás para volver a consultar la cuenta.

### Criterios del nombre

- El campo no puede quedar vacío.
- Debe incluir al menos dos palabras (como nombre y apellido) formadas por letras. Admite acentos, apóstrofes, guiones o puntos en casos como `O'Brien`, `Mary-Jane` o `Jr.`.
- No acepta números ni símbolos no permitidos.
- Tiene un límite de 80 caracteres.

---

## Consulta de cuentas

### Búsqueda por número

1. En la sección **Consultar cuenta**, escribe el número en **Número de cuenta**.
2. Haz clic en **Buscar** o presiona `Enter`.

Si escribes el número sin ceros iniciales (por ejemplo, `1` en lugar de `0001`), el sistema lo completa con ceros a la izquierda hasta llegar a cuatro dígitos.

### Visualización de datos

Cuando la cuenta existe, se actualizan el **Titular**, el **Saldo disponible** y la tabla del **Historial de movimientos**, y la barra de estado confirma que la cuenta fue cargada. Si el número no corresponde a ninguna cuenta registrada, aparece un aviso de error y se limpia la información mostrada en pantalla.

El historial muestra los movimientos del más antiguo al más reciente. Si hay más filas de las que caben en la tabla, usa la barra de desplazamiento lateral.

---

## Depósitos y retiros

### Registro de operaciones

Antes de operar, asegúrate de tener una cuenta creada o consultada en pantalla. Si no hay cuenta activa, el programa muestra una advertencia para que primero abras o busques una.

1. Escribe el monto en **Importe (MXN)**.
2. Elige **Depositar** para sumar al saldo, o **Retirar** para restar.

> **Importante:** presionar `Enter` dentro del campo de importe **siempre realiza un depósito**. Para retirar, usa el botón **Retirar**.

### Formatos admitidos

- Cantidades positivas con hasta dos decimales.
- Con o sin signo `$` y con o sin comas de miles.

| Ejemplo | ¿Válido? |
|---|---|
| `650` | Sí |
| `1000` | Sí |
| `1,000.00` | Sí |
| `$350.50` | Sí |
| `0` o `-50` | No, no es mayor a cero |
| `10.555` | No, tiene más de dos decimales |
| `abc` | No, no es un número |

El importe máximo por operación es **$999,999,999.99**.

### Efecto en el saldo

Cada operación válida actualiza el saldo disponible y agrega una fila al historial de movimientos. Retirar exactamente el total del saldo disponible deja el saldo en `$0.00`.

---

## Validaciones y mensajes de rechazo

Cuando una operación no cumple con las reglas del sistema, se muestra un mensaje de error y la barra de estado cambia a rojo, **sin modificar el saldo ni el historial**. Las operaciones rechazadas no se guardan y por eso no aparecen en la tabla de movimientos.

- **Importe inválido:** ocurre si el campo está vacío, el monto es cero o negativo, supera los dos decimales, rebasa el límite máximo permitido o contiene caracteres no válidos.
- **Fondos insuficientes:** sucede al intentar retirar un importe mayor al saldo disponible. El mensaje indica cuánto saldo hay.
- **Cuenta inexistente:** aparece al buscar un número de cuenta que no existe en la base de datos.

| Mensaje | Qué hacer |
|---|---|
| *El nombre del titular no puede estar vacío.* | Escribe el nombre completo. |
| *Escribe el nombre completo del titular (nombre y apellido, solo letras).* | Usa nombre y apellido, solo con letras. |
| *Ingresa un número de cuenta.* | Escribe el número antes de buscar. |
| *La cuenta 'XXXX' no existe.* | Revisa el número e intenta de nuevo. |
| *Primero busca o abre una cuenta.* | Abre o busca una cuenta antes de operar. |
| *Ingresa un importe.* | Escribe un monto. |
| *Ingresa un número válido (ej. 100.50).* | Usa solo dígitos, punto decimal, `$` o comas de miles. |
| *El importe debe ser mayor a cero.* | Escribe un monto positivo. |
| *El importe no puede tener más de 2 decimales.* | Usa máximo dos decimales. |
| *El importe no puede exceder $999,999,999.99.* | Escribe un monto menor. |
| *Fondos insuficientes. Saldo disponible: $X* | Retira un monto igual o menor al saldo. |

---

## Persistencia de la información

Cada operación válida guarda el cambio de saldo y el registro del movimiento dentro de una misma transacción en SQLite (`banco.db`, que se crea en la carpeta `src/`). Si cierras la aplicación y vuelves a abrirla, al consultar una cuenta verás conservados su saldo actual y su historial completo.

Para continuar después de reiniciar: abre la aplicación, escribe el número de la cuenta y haz clic en **Buscar**.

> **Empezar de cero:** cierra la aplicación y elimina el archivo `src/banco.db`. Al abrirla de nuevo se creará una base de datos vacía. Esto borra todas las cuentas y movimientos. El mismo paso se necesita si aparece el aviso de que la base de datos existente usa un esquema anterior.
