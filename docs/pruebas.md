# Pruebas — Sistema Bancario de Escritorio

| Dato | Valor |
|---|---|
| Estudiante | |
| Fecha de ejecución | 05/12/2026 |
| Sistema operativo | |
| Versión de Python | |
| Archivo probado | `src/Banco.py` |

> Datos ficticios. Las pruebas se ejecutaron con `python src/Banco.py`, partiendo de una base de datos vacía. Las capturas están en `docs/evidencias/`.

## Pruebas mínimas

Titular de prueba: `Ana López`.

| # | Prueba (pasos) | Resultado esperado | Resultado obtenido | Evidencia |
|---|---|---|---|---|
| 1 | **Abrir una cuenta.** Escribir `Ana López` en *Nombre del titular* y hacer clic en **Crear cuenta**. | Se asigna la cuenta `0001` y aparece el aviso de éxito. Titular: Ana López, saldo **$0.00** e historial vacío. | Se creó la cuenta `0001` con el aviso *Cuenta creada correctamente*. Titular Ana López, saldo $0.00, historial vacío y barra de estado en verde. | [01_apertura.png](evidencias/01_apertura.png) |
| 2 | **Depositar $1,000.00.** Escribir `1000` en *Importe (MXN)* y hacer clic en **Depositar**. | Saldo **$1,000.00**. El historial muestra 1 depósito de $1,000.00. | Saldo $1,000.00. El historial muestra 1 depósito de $1,000.00 con saldo $1,000.00. | [02_deposito.png](evidencias/02_deposito.png) |
| 3 | **Retirar $350.00.** Escribir `350` y hacer clic en **Retirar**. | Saldo **$650.00**. El historial muestra 2 movimientos. | Saldo $650.00. El historial muestra el depósito y un retiro de $350.00 con saldo $650.00. | [03_retiro.png](evidencias/03_retiro.png) |
| 4 | **Intentar retirar $700.00.** Escribir `700` y hacer clic en **Retirar**. | Mensaje *Fondos insuficientes. Saldo disponible: $650.00*. El saldo se conserva en **$650.00** y el historial sigue con 2 movimientos. | Apareció *Fondos insuficientes. Saldo disponible: $650.00* y la barra de estado en rojo. El saldo sigue en $650 (el cuadro de diálogo tapa los decimales) y el historial sigue con 2 movimientos. | [04_retiro_rechazado.png](evidencias/04_retiro_rechazado.png) |
| 5 | **Depositar un importe inválido.** Escribir `abc` y hacer clic en **Depositar**. | Mensaje *Ingresa un número válido (ej. 100.50).* El saldo se conserva en **$650.00** y el historial sigue con 2 movimientos. | Apareció *Ingresa un número válido (ej. 100.50).* y la barra de estado en rojo. El saldo sigue en $650 (el cuadro de diálogo tapa los decimales) y el historial sigue con 2 movimientos. | [05_importe_invalido.png](evidencias/05_importe_invalido.png) |
| 6 | **Reiniciar la aplicación.** Cerrarla y abrirla de nuevo; escribir `0001` en *Número de cuenta* y hacer clic en **Buscar**. | Titular Ana López, saldo **$650.00** y los 2 movimientos siguen disponibles. | Tras reiniciar y buscar `0001`: titular Ana López, saldo $650.00 y los 2 movimientos conservados. Barra de estado: *Cuenta 0001 cargada correctamente.* | [06_persistencia.png](evidencias/06_persistencia.png) |
| 7 | **Retirar exactamente $650.00.** Escribir `650` y hacer clic en **Retirar**. | Saldo **$0.00**. El historial muestra 3 movimientos. | Saldo $0.00. El historial muestra 3 movimientos; el último es un retiro de $650.00 con saldo $0.00. | [07_saldo_cero.png](evidencias/07_saldo_cero.png) |

## Historial esperado al final

| Operación | Importe | Saldo |
|---|---|---|
| Depósito | $1,000.00 | $1,000.00 |
| Retiro | $350.00 | $650.00 |
| Retiro | $650.00 | $0.00 |

## Capturas

### 1. Apertura de cuenta
![Apertura de cuenta](evidencias/01_apertura.png)

### 2. Depósito de $1,000.00
![Depósito](evidencias/02_deposito.png)

### 3. Retiro de $350.00
![Retiro](evidencias/03_retiro.png)

### 4. Retiro rechazado por fondos insuficientes
![Retiro rechazado](evidencias/04_retiro_rechazado.png)

### 5. Depósito rechazado por importe inválido
![Importe inválido](evidencias/05_importe_invalido.png)

### 6. Persistencia tras reiniciar
![Persistencia](evidencias/06_persistencia.png)

### 7. Retiro del saldo total
![Saldo en cero](evidencias/07_saldo_cero.png)
