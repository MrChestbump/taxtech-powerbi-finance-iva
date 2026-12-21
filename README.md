# Tax Tech & Finance Analytics — Cuadro de Mando Contable, Tesorería y Pre-Auditoría IVA (Power BI + Python)

Arquitectura analítica completa en **Power BI (esquema en estrella multi-hecho)** orientada al control de gestión financiero, seguimiento de tesorería/*aging* y **pre-auditoría automatizada del Modelo 303** bajo el Plan General de Contabilidad español (RD 1514/2007), la Ley del IVA (Ley 37/1992) y el marco de trazabilidad de los Sistemas Informáticos de Facturación (RD 1007/2023 — Reglamento Verifactu).

> **Cumplimiento RGPD (Reglamento UE 2016/679):** Todos los datos utilizados en este repositorio son **100 % sintéticos**, generados mediante un script reproducible en Python sin NIF ni datos reales de personas físicas o jurídicas.

---

## 1. Problema de Negocio Resuelto

En la mayoría de pymes y departamentos financieros en España, el cierre contable y la liquidación trimestral de IVA se siguen controlando mediante hojas de cálculo desconectadas, generando tres riesgos recurrentes:
1. **Descuadres entre contabilidad y libros registro de IVA** (facturas contabilizadas pero omitidas en el libro registro, o cuotas no deducibles del art. 96 LIVA registradas erróneamente en la cuenta `472`).
2. **Falta de visibilidad del circulante real**, confundiendo resultado devengado en PyG con tesorería disponible y morosidad vencida a más de 90 días.
3. **Dependencia de procesos manuales** que impiden escalar el control de gestión y preparar la trazabilidad exigida por el Reglamento Verifactu / SIF (plazo único de adaptación al 6 de octubre de 2028 según RDL 43/2026).

---

## 2. Arquitectura del Modelo de Datos (Esquema en Constelación)

El modelo evita las tablas planas y separa las tres granularidades económico-fiscales en **3 tablas de hechos** que comparten **5 dimensiones conformadas** (relaciones `1:*`, dirección de filtro única, sin filtrado bidireccional):

```text
                      ┌──────────────────┐
                      │  Dim_Calendario  │ (Fecha, Periodo_303, Vencimiento_303)
                      └────────┬─────────┘
         ┌─────────────────────┼─────────────────────┐
         │ (Activa)            │ (Activa + Inactiva) │ (Activa + Inactiva)
         ▼                     ▼                     ▼
┌─────────────────┐   ┌───────────────────┐   ┌─────────────────┐
│   Fact_Diario   │   │ Fact_Vencimientos │   │  Fact_LibroIVA  │
│ (Apuntes PGC)   │   │ (Cobros/Pagos)    │   │ (Modelo 303/SIF)│
└────────┬────────┘   └────────┬──────────┘   └────────┬────────┘
         │                     │                       │
  ┌──────┴──────┐              │                ┌──────┴───────┐
  ▼             ▼              ▼                ▼              ▼
Dim_PlanContable Dim_CentrosCoste  Dim_Terceros (Común a las 3)  Dim_TiposIVA
```

### Relaciones Inactivas Activadas por DAX (`USERELATIONSHIP`)
* `Dim_Calendario[Fecha]` → `Fact_Vencimientos[Fecha_Cobro_Pago]`: cálculo de flujo de caja real cobrado/pagado en el periodo.
* `Dim_Calendario[Fecha]` → `Fact_LibroIVA[Fecha_Operacion]`: auditoría del devengo real del IVA (art. 75 LIVA) frente a la fecha de expedición.
* `Dim_PlanContable[Cuenta_ID]` → `Fact_LibroIVA[Cuenta_Base_ID]`: cruce de auditoría entre la base del libro de IVA y la cuenta de gasto/ingreso.

---

## 3. Estructura del Repositorio

```text
taxtech-powerbi-finance-iva/
├── README.md                                 # Documentación técnica y guía de despliegue
├── .gitignore                                # Exclusión de temporales, CSV generados y caché Power BI
├── python/
│   └── generar_dataset_taxtech.py            # Generador de 8 CSV sintéticos con integridad de partida doble
├── power_query/
│   ├── Dim_Calendario.pq                     # Calendario fiscal español (Periodo_303 y vencimientos AEAT)
│   ├── Fact_Diario.pq                        # Limpieza y tipado Currency.Type para el dataset sintético
│   └── Fact_Diario_Produccion_ERP.pq         # Motor determinista de etiquetado PGC para ERPs reales
├── dax/
│   └── medidas_contable_iva.dax              # Medidas de PyG, Balance semi-aditivo, Tesorería y Pre-Auditoría 303
└── powerbi/
    └── README.md                             # Checklist de montaje del archivo .pbix / proyecto .pbip
```

---

## 4. Casos de Auditoría Fiscal Incluidos en el Dataset Sintético

El script `python/generar_dataset_taxtech.py` genera dos ejercicios (**2025 cerrado** con apertura, regularización `129` y cierre; **2026 abierto** hasta el 30/11/2026) e inyecta **dos anomalías controladas** para demostrar el funcionamiento del motor de alertas con tolerancia cero (`0,00 €`):

| Periodo | Tipo de Anomalía Inyectada | Descuadre Esperado en Power BI | Fundamento Normativo |
| :--- | :--- | :--- | :--- |
| **`2026-3T`** (18/09/2026) | Factura emitida a `CLI-001` contabilizada en `477` pero omitida en `Fact_LibroIVA`. | `[Descuadre IVA Repercutido] = +420,00 €` | Concordancia contabilidad vs. Libro Registro de Facturas Expedidas (RD 1624/1992). |
| **`2026-4T`** (22/10/2026) | Factura recibida de `PRV-005` contabilizada como IVA deducible en `472`, pero clasificada como no deducible en `Fact_LibroIVA`. | `[Descuadre IVA Soportado] = +189,00 €` | Exclusión del derecho a deducir en atenciones a clientes (**art. 96.Uno.5.º LIVA**). |

---

## 5. Diseño Visual del Informe (3 Páginas — Estándar IBCS)

1. **Página 1 — Dirección y PyG:** KPIs de Cifra de Negocios, EBITDA, Margen EBITDA % y Resultado Neto con comparativa interanual (`YoY %`), evolución mensual, rentabilidad por línea de negocio y matriz PyG analítica desplegable hasta subcuenta PGC de 8 dígitos.
2. **Página 2 — Tesorería y *Aging*:** Saldo acumulado del Grupo 57, cartera viva de cobros/pagos, alerta de impagados >90 días, `DSO` (con umbral legal de 60 días de la Ley 3/2004), gráfico de cobros/pagos reales y segmentación dinámica de *aging* por tramos.
3. **Página 3 — Pre-Auditoría Modelo 303 y Control IVA:** Liquidación estimada por casillas (`07/09`, `28/29`, `59`), semáforos de descuadre con tolerancia cero, matriz histórica de los 8 trimestres y tabla de trazabilidad por NIF/tercero que aísla el origen exacto de cada anomalía, junto con el estado de confirmación `SIF/Verifactu`.

---

## 6. Guía de Arranque Rápido (*Quick Start*)

1. **Generar el dataset sintético** (requiere únicamente Python 3, sin dependencias externas):
   ```bash
   python python/generar_dataset_taxtech.py
   ```
   Se creará la carpeta `dataset_powerbi_taxtech/` con los 8 archivos CSV en UTF-8 con formato regional español (`;` y coma decimal).
2. **Cargar en Power BI Desktop:**
   * Crea `Dim_Calendario` con el código de `power_query/Dim_Calendario.pq` y márcala como **Tabla de fechas**.
   * Carga `Fact_Diario.csv` aplicando `power_query/Fact_Diario.pq` (actualizando la variable `RutaArchivo`) y el resto de CSV asegurando tipo **Texto** en cuentas PGC y **Número decimal fijo (`Currency`)** en importes.
3. **Configurar relaciones y medidas DAX:**
   * Establece las relaciones `1:*` indicadas en el diagrama y crea la tabla auxiliar `_Medidas` con las fórmulas de `dax/medidas_contable_iva.dax`.
   * Crea la tabla desconectada `Dim_TramosAging` para el gráfico de *aging* dinámico.
4. **Guardar como Proyecto de Power BI (`.pbip`):** Recomendado para mantener el control de versiones del modelo semántico (TMDL/JSON) directamente en GitHub.

---

## 7. Fuentes y Referencias Normativas y Técnicas

* **Real Decreto 1514/2007, de 16 de noviembre** — Plan General de Contabilidad (PGC).
* **Ley 37/1992, de 28 de diciembre** — Ley del Impuesto sobre el Valor Añadido (arts. 75, 96.Uno.5.º, 102–106).
* **Real Decreto 1624/1992, de 29 de diciembre** — Reglamento del IVA (art. 71.4, plazos del Modelo 303).
* **Real Decreto 1007/2023** (Reglamento Verifactu), **Orden HAC/1177/2024** y **Real Decreto-ley 43/2026** (ampliación de plazo SIF al 6 de octubre de 2028).
* **Ley 3/2004, de 29 de diciembre** — Medidas de lucha contra la morosidad en las operaciones comerciales.
* **Reglamento (UE) 2016/679 (RGPD)** — Protección de datos y uso de datos sintéticos anonimizados.
* **Microsoft Learn** — *Star schema guidance for Power BI*, *Power Query M Reference*, *Power BI Desktop Projects (PBIP)*.
* **IBCS** — *International Business Communication Standards* para *reporting* financiero.
