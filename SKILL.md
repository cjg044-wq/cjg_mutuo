---
name: cjg_mutuo
description: Arma un CONTRATO DE MUTUO (préstamo de dinero entre particulares) en PDF con el formato del estudio, a partir de los datos de las partes, CBU, monto, fecha de transferencia y forma de devolución. Usar con /cjg_mutuo o cuando Cristian pida un contrato de mutuo o préstamo.
---

# cjg_mutuo — Contrato de mutuo en PDF

Genera el contrato de mutuo con el formato del estudio (basado en el modelo "Contrato Donación Caucas"):
A4, una página, título centrado con línea, texto justificado en DejaVu Sans, cláusulas con título en el
mismo renglón ("PRIMERA — OBJETO. …") y firmas con línea arriba, nombre en negrita y DNI.

## 1. Datos que hay que pedir

Cristian pasa los datos; si falta alguno de los obligatorios, preguntar todo lo que falte en un solo mensaje antes de generar.

**Obligatorios**
- **Partes:** quién presta (mutuante) y quién recibe (mutuario/a). De cada una: nombre completo, DNI, CUIL y domicilio. Si manda fotos del DNI, sacar los datos de ahí: el frente tiene el nombre, el DNI y el sexo, y el dorso el domicilio y el CUIL. Cotejar con la zona MRZ.
- **CBU/CVU** de la cuenta que envía y de la que recibe. Si es CVU, poner `"tipo_cuenta": "CVU"`.
- **Monto** prestado.
- **Fecha de la transferencia.** Salvo que diga otra cosa, el contrato lleva la misma fecha.
- **Forma de devolución:** cantidad de cuotas, fecha de la primera (o la forma de calcularla) y día de vencimiento, o pago único con su fecha. Aclarar si devenga interés.

**Con valores por defecto (avisar cuál se usó)**
- Ciudad del contrato y jurisdicción: la del domicilio de las partes si coinciden. Si no, preguntar.
- Sexo: sale del DNI. Define "EL MUTUANTE / LA MUTUANTE", "EL MUTUARIO / LA MUTUARIA" y "Sr./Sra.".
- Interés: sin interés, salvo que se indique otra cosa.
- Cancelación anticipada: incluida, total o parcial.
- **No** incluir la forma de pago de las cuotas (por ejemplo, por transferencia) salvo que se pida.

**Validaciones antes de generar**
- Cada CBU o CVU tiene 22 dígitos.
- El CUIL coincide con el DNI.
- Si las cuotas no dan exacto, pedir el monto de la cuota (`monto_cuota`).
- Si la forma de devolución es ambigua, interpretarla, decir cómo se interpretó y mostrar las fechas de la primera y la última cuota. Ejemplo: "dentro de 6 meses en 10 cuotas" se tomó como 6 meses de gracia y primera cuota el día pactado del mes siguiente.

## 2. Generar

1. Escribir un JSON con la estructura de `ejemplos/datos_ejemplo.json`:
   - `fecha_contrato`, `fecha_transferencia`: formato ISO AAAA-MM-DD.
   - `mutuante` / `mutuario`: `nombre`, `sexo` (M/F), `dni` (con puntos), `cuil`, `domicilio` (texto completo, ej. "Osvaldo Soriano 1583, barrio Castelli 1, ciudad de Río Cuarto, provincia de Córdoba"), `cbu`, `tipo_cuenta` (opcional, CBU por defecto).
   - `monto`: número.
   - `devolucion`: `{"tipo":"cuotas","cantidad":N,"primer_vencimiento":"AAAA-MM-DD","monto_cuota":opcional}` o `{"tipo":"pago_unico","fecha":"AAAA-MM-DD"}`.
   - `interes`: `null` (sin interés) o el texto que completa la frase "El presente préstamo devengará …". Ej.: "un interés compensatorio del 3% mensual sobre saldo".
   - `cancelacion_anticipada`: true/false.
   - `clausulas_extra`: lista de `{"titulo","texto"}`, que se insertan antes de domicilios y jurisdicción.
2. Ejecutar `python3 scripts/generar_mutuo.py datos.json Contrato_Mutuo_<Apellido>.pdf`. Requiere reportlab y fuentes DejaVu.
3. Verificar con `pdftotext` que montos, fechas y CBU estén bien y que entre en una página. Renderizar la página y mirarla.
4. Entregar el PDF directamente.

## 3. Cláusulas que genera

1. Encabezado: lugar, fecha, partes con DNI, CUIL y domicilio.
2. PRIMERA — OBJETO: monto en letras y números.
3. SEGUNDA — TRANSFERENCIA BANCARIA: fecha y CBU de origen y de destino. El verbo se ajusta solo: "se realiza", "se realizó" o "se realizará".
4. TERCERA — RECEPCIÓN Y ACEPTACIÓN: el contrato funciona como recibo.
5. CUARTA — RESTITUCIÓN: cuotas con primera y última fecha, o pago único.
6. QUINTA — AUSENCIA DE INTERESES o INTERESES.
7. CANCELACIÓN ANTICIPADA.
8. Cláusulas extra.
9. DOMICILIOS Y JURISDICCIÓN: telegrama colacionado y tribunales ordinarios de la ciudad indicada.
10. RENUNCIAS: excusión, división y recusación sin causa.
11. CONFORMIDAD: dos ejemplares.
