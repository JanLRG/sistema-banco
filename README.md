# Sistema Bancario de Escritorio

Aplicación de escritorio en **Python + Tkinter + SQLite** para administrar cuentas bancarias ficticias: abrir cuentas, consultarlas por número, depositar, retirar y revisar el historial de movimientos.

Proyecto del **Examen práctico final** de *Programación Orientada a Objetos* (DEA-F-30H). Todos los datos que aparecen en la documentación son ficticios.

## Funciones

- **Abrir cuenta:** valida que el nombre sea completo, asigna un número único de 4 dígitos e inicia con saldo $0.00.
- **Consultar cuenta:** busca por número y muestra titular, saldo e historial.
- **Depositar y retirar:** acepta importes positivos con hasta 2 decimales y rechaza importes inválidos, cuentas inexistentes y fondos insuficientes.
- **Historial:** registra tipo de operación, importe, saldo resultante y fecha de cada movimiento válido.
- **Persistencia:** los datos se conservan en SQLite al cerrar y reabrir la aplicación.

## Inicio rápido

Requisitos: Python 3.8 o superior con `tkinter`. No se instalan librerías externas.

```bash
git clone https://github.com/JanLRG/sistema-banco.git
cd sistema-banco
python src/Banco.py
```

La base de datos `src/banco.db` se crea automáticamente la primera vez que se ejecuta. Detalles y solución de problemas en la [guía de instalación](docs/guia_instalacion.md).

## Documentación

| Documento | Contenido |
|---|---|
| [Guía de instalación y ejecución](docs/guia_instalacion.md) | Instalar requisitos, obtener el proyecto y ejecutarlo desde cero. |
| [Manual de usuario](docs/Manual_de_Usuario.md) | Cómo usar cada función de la ventana y qué significan los mensajes. |
| [Pruebas](docs/pruebas.md) | Casos mínimos con resultados esperados, obtenidos y evidencias. |

## Estructura del proyecto

```text
sistema-banco/
├── docs/
│   ├── evidencias/             # Capturas de las pruebas (evidencia1.png ... evidencia7.png)
│   ├── guia_instalacion.md
│   ├── manual_usuario.md
│   └── pruebas.md
├── src/
│   └── Banco.py                # Código fuente (banco.db se genera aquí al ejecutar)
├── .gitignore
└── README.md
```

## Diseño orientado a objetos

El código separa tres capas, cada una con una responsabilidad clara:

| Clase | Capa | Responsabilidad |
|---|---|---|
| `BancoGUI` | Interfaz | Dibuja la ventana Tkinter, recoge los datos y muestra resultados o errores. No contiene reglas bancarias. |
| `BancoService` | Reglas de negocio | Valida titular, número de cuenta e importes; ejecuta depósitos y retiros. |
| `DatabaseManager` | Acceso a datos | Crea el esquema SQLite y ejecuta consultas parametrizadas dentro de transacciones. |

Flujo de una operación: `BancoGUI` → `BancoService` → `DatabaseManager` → SQLite. Los errores de negocio y de base de datos se manejan con la excepción `BancoError`, y la interfaz los muestra con un mensaje claro.

**Decisiones de diseño**

- Los importes se manejan con `Decimal` y se guardan en **centavos enteros**, para evitar errores de redondeo de `float`.
- El saldo y el movimiento se guardan en **una misma transacción**: si algo falla, se hace rollback y no cambia nada.
- Un retiro con fondos insuficientes se rechaza dentro del propio `UPDATE` (`saldo + delta >= 0`), por lo que no queda ni un saldo negativo ni un movimiento registrado.
- Todas las consultas SQL son **parametrizadas**.
- La base guarda una versión de esquema (`PRAGMA user_version`) para detectar bases antiguas.

## Autor

- **Estudiante:** Jan Lorenzo Ramírez Guerrero
- **Materia:** Programación Orientada a Objetos
- **Profesora:** M.E.R. Maira Selene Rios Gomez
