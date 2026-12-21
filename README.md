# Tax Tech y Finance Analytics — Cuadro de mando contable, tesorería y pre-auditoría del IVA

[![Power BI](https://img.shields.io/badge/Power%20BI-modelo%20semántico-F2C811?style=flat-square&logo=powerbi&logoColor=111111)](https://learn.microsoft.com/power-bi/)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![DAX](https://img.shields.io/badge/DAX-medidas-5C2D91?style=flat-square)](dax/medidas_contable_iva.dax)
[![Power Query M](https://img.shields.io/badge/Power%20Query-M-217346?style=flat-square)](power_query/)
[![Licencia MIT](https://img.shields.io/badge/Licencia-MIT-555555?style=flat-square)](LICENSE)

Modelo analítico en **Power BI** (esquema en constelación) para el control de gestión financiero, la tesorería y la **pre-auditoría del Modelo 303**. Parte del Plan General de Contabilidad (RD 1514/2007), de la Ley del IVA (Ley 37/1992) y de la trazabilidad de los sistemas informáticos de facturación (RD 1007/2023, Reglamento Verifactu).

> **RGPD (Reglamento UE 2016/679).** Todos los datos de este repositorio son **sintéticos**. Los NIF y las razones sociales son ficticios y los genera [`python/generar_dataset_taxtech.py`](python/generar_dataset_taxtech.py) con `random.seed(42)`. No hay datos de personas físicas ni jurídicas reales.

## Índice

1. [Resumen ejecutivo](#resumen-ejecutivo)
2. [Qué demuestra este proyecto](#qué-demuestra-este-proyecto)
3. [Problema de negocio](#problema-de-negocio)
4. [Arquitectura del modelo](#arquitectura-del-modelo)
5. [Estructura del repositorio](#estructura-del-repositorio)
6. [Casos de auditoría fiscal](#casos-de-auditoría-fiscal)
7. [Diseño del informe (IBCS)](#diseño-del-informe-ibcs)
8. [Guía de arranque rápido](#guía-de-arranque-rápido)
9. [Referencias](#referencias)

## Resumen ejecutivo

- **3 tablas de hechos** (`Fact_Diario`, `Fact_Vencimientos`, `Fact_LibroIVA`) y **5 dimensiones conformadas** (`Dim_Calendario`, `Dim_PlanContable`, `Dim_CentrosCoste`, `Dim_Terceros`, `Dim_TiposIVA`), con filtro unidireccional.
- **2 ejercicios fiscales**: 2025 cerrado (apertura, regularización de la `129` y cierre) y 2026 abierto hasta el 30/11/2026. **8 trimestres** de Modelo 303 (2025-1T a 2026-4T) conciliados con tolerancia **0,00 €**: seis cierran a 0,00 € y los dos restantes son las anomalías sembradas. El 4T de 2026 solo tiene octubre y noviembre.
- **2 anomalías fiscales** inyectadas y trazadas por NIF: `CLI-001` / `B15000001` (**+420,00 €** de IVA repercutido en 2026-3T, factura omitida en el libro) y `PRV-005` / `B15111105` (**+189,00 €** de IVA soportado en 2026-4T, gasto del art. 96 LIVA contabilizado en la `472`).
- **34 medidas DAX** en [`dax/medidas_contable_iva.dax`](dax/medidas_contable_iva.dax): PyG, balance semi-aditivo, tesorería, *aging*, pre-auditoría del 303 y formato condicional IBCS.
- **Partida doble validada con `assert`**: cada asiento exige debe = haber al generarse (587 asientos, 1.517 apuntes) y el script vuelve a comprobar el cuadre global, en céntimos, antes de escribir los CSV.

## Qué demuestra este proyecto

Competencias que cubre el modelo, alineadas con un rol de Tax Tech o Finance Analytics en España:

- **Modelado dimensional en constelación.** Tres granularidades (apuntes, efectos de cobro/pago y libro registro de IVA) comparten dimensiones conformadas. Las relaciones son `1:*` y de filtro único; no hay bidireccionales. Cobro real, devengo y cuenta de contrapartida quedan en relaciones inactivas. `USERELATIONSHIP` activa hoy la fecha de cobro/pago; las otras dos existen para no distorsionar el cuadre por defecto.
- **PGC y estados financieros.** Plan a 8 dígitos, PyG analítica hasta subcuenta, EBITDA marcado en dimensión y balance semi-aditivo. El saldo distingue apertura, regularización, liquidación de IVA y cierre, para no duplicar el balance si el ERP reabre el ejercicio.
- **Conciliación contable-fiscal y Modelo 303.** Cruce de las subcuentas `477` y `472` con el libro registro, casillas de referencia (`07/09`, `28/29`, `59`) y tolerancia 0,00 €. La matriz cubre los 8 trimestres y la alerta llega hasta el NIF del tercero.
- **LIVA.** El devengo del art. 75 queda preparado en la relación inactiva `Fecha_Operacion`. El art. 96.Uno.5.º (atenciones a clientes) se modela como IVA soportado **no deducible**, no como operación exenta: la prorrata vive en `Porcentaje_Deducible`.
- **Verifactu / SIF.** Cada registro del libro lleva estado de envío (`Enviado_Verifactu`, `Validado_SIF`). El marco de plazo es el del Real Decreto-ley 43/2026: adaptación única de los SIF al **6 de octubre de 2028**.
- **Control interno.** Las dos anomalías están sembradas a propósito, con importe, fecha, tercero y NIF conocidos, para demostrar que el semáforo no es decorativo. Si un asiento no cuadra, el `assert` detiene el script antes de escribir el CSV.
- **Estándar IBCS.** Tres páginas, comparativa interanual, desviación frente a un umbral explícito (0,00 € en IVA; 60 días de la Ley 3/2004 en el DSO) y color solo cuando hay excepción.

## Problema de negocio

En muchas pymes y departamentos financieros en España el cierre y la liquidación trimestral de IVA siguen en hojas de cálculo desconectadas. El modelo ataca tres riesgos:

1. **Descuadre entre contabilidad y libros registro de IVA**: factura contabilizada y omitida en el libro, o cuota no deducible del art. 96 LIVA llevada por error a la cuenta `472`.
2. **Circulante mal leído**: confundir el resultado devengado de la PyG con la tesorería y con la morosidad a más de 90 días.
3. **Proceso manual que no escala** y que no deja rastro suficiente para el Reglamento Verifactu / SIF. El plazo único de adaptación de los sistemas informáticos de facturación es el **6 de octubre de 2028**, según el Real Decreto-ley 43/2026, de 24 de noviembre (BOE de 25 de noviembre de 2026).

## Arquitectura del modelo

Relaciones `1:*`, filtro de la dimensión hacia el hecho. Línea continua: relación activa. Línea discontinua: relación inactiva.

```mermaid
flowchart TB
    Cal["Dim_Calendario"]
    PGC["Dim_PlanContable"]
    CC["Dim_CentrosCoste"]
    Ter["Dim_Terceros"]
    IVA["Dim_TiposIVA"]

    Diario["Fact_Diario"]
    Vto["Fact_Vencimientos"]
    Libro["Fact_LibroIVA"]

    Cal -->|Fecha_Asiento| Diario
    Cal -->|Fecha_Vencimiento| Vto
    Cal -.->|Fecha_Cobro_Pago inactiva| Vto
    Cal -->|Fecha_Expedicion| Libro
    Cal -.->|Fecha_Operacion inactiva| Libro

    PGC -->|Cuenta_ID| Diario
    PGC -.->|Cuenta_Base_ID inactiva| Libro
    CC -->|CC_ID| Diario
    Ter -->|Tercero_ID| Diario
    Ter -->|Tercero_ID| Vto
    Ter -->|Tercero_ID| Libro
    IVA -->|TipoIVA_ID| Libro
```

`USERELATIONSHIP` está usado en [`Cobros Reales Periodo`](dax/medidas_contable_iva.dax) y [`Pagos Reales Periodo`](dax/medidas_contable_iva.dax) para activar `Fecha_Cobro_Pago`. La activa de ese hecho sigue siendo `Fecha_Vencimiento`.

`Fecha_Operacion` (devengo, art. 75 LIVA) y `Cuenta_Base_ID` (cuenta de ingreso o gasto del libro) están definidas y **ninguna medida las activa**. Así el cuadre del 303 no mezcla fecha de expedición con fecha de operación, y un filtro del plan contable no recorta el libro hasta ocultar un descuadre de `472`/`477`.

`Dim_TramosAging` no es dimensión conformada: es una tabla calculada desconectada para el gráfico de *aging*. El código comentado está al final del bloque de tesorería del fichero DAX.

## Estructura del repositorio

```text
taxtech-powerbi-finance-iva/
├── LICENSE                                   # MIT — Copyright (c) 2026 Jesús Mosquera
├── README.md
├── .gitignore                                # Ignora *.csv salvo dataset_powerbi_taxtech/*.csv
├── dataset_powerbi_taxtech/                  # 8 CSV sintéticos versionados, listos para Power BI
│   ├── Dim_Calendario.csv
│   ├── Dim_CentrosCoste.csv
│   ├── Dim_PlanContable.csv
│   ├── Dim_Terceros.csv
│   ├── Dim_TiposIVA.csv
│   ├── Fact_Diario.csv
│   ├── Fact_LibroIVA.csv
│   └── Fact_Vencimientos.csv
├── python/
│   └── generar_dataset_taxtech.py            # Regenera los 8 CSV; random.seed(42); --output opcional
├── power_query/
│   ├── CarpetaDatos.pq                       # Parámetro de ruta; sin rutas absolutas en las consultas
│   ├── Dim_Calendario.pq                     # Periodo_303 y vencimiento en día fijo
│   ├── Fact_Diario.pq                        # Tipado Currency.Type del extracto sintético
│   └── Fact_Diario_Produccion_ERP.pq         # Reetiqueta Tipo_Asiento por composición de cuentas PGC
├── dax/
│   └── medidas_contable_iva.dax              # 34 medidas
└── powerbi/
    └── README.md                             # Checklist para montar el .pbix / .pbip
```

`.gitignore` descarta cualquier `*.csv` suelto y **reincorpora** los de esta carpeta con `!dataset_powerbi_taxtech/*.csv`. Los ocho ficheros forman parte del repositorio; no hace falta generarlos para abrir el modelo.

| Fichero | Filas | Contenido verificado |
| :--- | ---: | :--- |
| `Dim_Calendario.csv` | 730 | Del 01/01/2025 al 31/12/2026. Sin `Vencimiento_303`: esa columna la calcula la consulta M. |
| `Dim_PlanContable.csv` | 22 | Subcuentas de 8 dígitos, bloque PyG/Balance, flag de EBITDA y de tesorería. |
| `Dim_Terceros.csv` | 11 | 5 clientes (incluido `CLI-005`, IE), 5 proveedores y el tercero interno. |
| `Dim_TiposIVA.csv` | 5 | General 21 % y 10 %, intracomunitario 0 % y no deducible del art. 96. |
| `Dim_CentrosCoste.csv` | 4 | Estructura, consultoría, producto y operaciones. |
| `Fact_Diario.csv` | 1.517 | 587 asientos. Debe = haber en cada asiento y en el diario completo. |
| `Fact_Vencimientos.csv` | 276 | Cobros y pagos. Estado y liquidado son la foto actual, no un histórico. |
| `Fact_LibroIVA.csv` | 277 | 276 facturas del ciclo más el gasto no deducible. La factura de +420,00 € no está. |

## Casos de auditoría fiscal

El generador siembra dos roturas controladas. El resto de trimestres cuadra a 0,00 € en repercutido y en soportado deducible. El propio script lo comprueba con `assert` antes de escribir.

| Periodo | Anomalía | Descuadre en Power BI | Fundamento |
| :--- | :--- | :--- | :--- |
| **2026-3T** (18/09/2026) | Factura a `CLI-001` (`B15000001`) en el diario (`477`, +420,00 €) y **omitida** en `Fact_LibroIVA`. | `[Descuadre IVA Repercutido] = +420,00 €` | Concordancia contabilidad / libro registro de facturas expedidas (RD 1624/1992). |
| **2026-4T** (22/10/2026) | Factura de `PRV-005` (`B15111105`) contabilizada como deducible en `472` (+189,00 €) y clasificada en el libro como `IVA_SOP_21_NODED`. | `[Descuadre IVA Soportado] = +189,00 €` | Limitación del derecho a deducir: atenciones a clientes (**art. 96.Uno.5.º LIVA**). |

`IVA_SOP_21_NODED` tiene régimen **No deducible** y `Porcentaje_Deducible = 0,00`. Un gasto del art. 96 no es una operación exenta: el IVA se ha soportado, pero no se deduce. El régimen **Exento** se reserva a la entrega intracomunitaria al 0 % (`IVA_REP_00_UE`, casilla 59, cliente `CLI-005` en Irlanda). Las medidas de cuota no filtran por el texto del régimen; multiplican por `Porcentaje_Deducible` mediante `RELATED` sobre la relación activa con `Dim_TiposIVA`.

## Diseño del informe (IBCS)

1. **Dirección y PyG.** Cifra de negocios, EBITDA, margen y resultado, con variación interanual, evolución mensual, rentabilidad por línea y PyG desplegable hasta la subcuenta de 8 dígitos.
2. **Tesorería y *aging*.** Saldo del grupo 57, cartera viva, impagados de más de 90 días, DSO (el denominador es el cargo real en la `430`, con el IVA repercutido de verdad, no un 21 % plano) y cobros/pagos por la fecha de tesorería.
3. **Pre-auditoría del Modelo 303.** Liquidación estimada, semáforo con tolerancia cero, los 8 trimestres y el detalle por NIF que aísla cada anomalía, junto al estado SIF/Verifactu.

`[Clientes Vencido Mas 90d]` y `[Cartera por Tramo Aging]` envejecen la **cartera abierta hoy** contra la fecha de corte. No reconstruyen la foto que habría visto un cierre anterior: `Estado` e `Importe_Liquidado` no están historificados.

## Guía de arranque rápido

Los **8 CSV ya están** en [`dataset_powerbi_taxtech/`](dataset_powerbi_taxtech/) (UTF-8 con BOM, separador `;`, coma decimal), listos para cargar en Power BI. No hace falta ejecutar nada para empezar.

Para regenerarlos de forma determinista, desde cualquier directorio:

```bash
python3 python/generar_dataset_taxtech.py
```

`random.seed(42)` fija el extracto. La carpeta de salida es la del repositorio (`Path(__file__)`), no el directorio de trabajo. Para escribir en otro sitio:

```bash
python3 python/generar_dataset_taxtech.py --output /ruta/alternativa
```

El script exige Python 3.9 o superior y no instala dependencias. Si un asiento no cuadra, o si algún trimestre distinto de las dos anomalías se separa de 0,00 €, termina con `AssertionError` y no publica el CSV.

Montaje en Power BI Desktop:

1. Crea el parámetro de texto `CarpetaDatos` con la ruta absoluta de `dataset_powerbi_taxtech`, **con la barra final**. Plantilla y ejemplo: [`power_query/CarpetaDatos.pq`](power_query/CarpetaDatos.pq). Las consultas de hechos no llevan rutas de disco.
2. Crea `Dim_Calendario` con [`power_query/Dim_Calendario.pq`](power_query/Dim_Calendario.pq) y márcala como **tabla de fechas** sobre `Fecha`. Ordena `Mes_Nombre` por `Mes_Num` y `Periodo_303` por `AñoTrimestre`. `Vencimiento_303` usa el día fijo del art. 71.4 del Reglamento del IVA (20 de abril, 20 de julio, 20 de octubre y 30 de enero), **sin pasarlo al siguiente día hábil** aunque caiga en fin de semana o festivo. El CSV del calendario no trae esa columna: es la consulta M quien la calcula.
3. Carga `Fact_Diario.csv` con [`power_query/Fact_Diario.pq`](power_query/Fact_Diario.pq). El resto de CSV: cuentas y terceros en **texto**, importes en **número decimal fijo** (`Currency`). Para un extracto real de ERP, [`Fact_Diario_Produccion_ERP.pq`](power_query/Fact_Diario_Produccion_ERP.pq) recalcula `Tipo_Asiento` por la composición de cuentas (regularización `129`, liquidación `472/477` contra `4750/4700`, cierre y apertura).
4. Crea las relaciones del diagrama (activas e inactivas). Crea la tabla `_Medidas` con las 34 fórmulas y la tabla desconectada `Dim_TramosAging` (código comentado en el fichero DAX).
5. Guarda como **proyecto de Power BI (`.pbip`)** para versionar el modelo en TMDL/JSON. Checklist: [`powerbi/README.md`](powerbi/README.md).

## Referencias

* **Real Decreto 1514/2007, de 16 de noviembre** — Plan General de Contabilidad.
* **Ley 37/1992, de 28 de diciembre**, del IVA — arts. 75 (devengo), 96.Uno.5.º (limitación del derecho a deducir) y 102 a 106 (deducciones).
* **Real Decreto 1624/1992, de 29 de diciembre** — Reglamento del IVA (libros registro y art. 71.4, plazos del Modelo 303).
* **Real Decreto 1007/2023** — Reglamento Verifactu. **Orden HAC/1177/2024**.
* **Real Decreto-ley 43/2026, de 24 de noviembre** (BOE de 25 de noviembre de 2026) — plazo único de adaptación de los SIF al **6 de octubre de 2028**.
* **Ley 3/2004, de 29 de diciembre** — lucha contra la morosidad; umbral de 60 días usado como referencia del DSO.
* **Reglamento (UE) 2016/679 (RGPD)** — los datos de este repositorio son sintéticos.
* **Microsoft Learn** — guía de esquema en estrella para Power BI, referencia de Power Query M y proyectos de Power BI Desktop (PBIP).
* **IBCS** — *International Business Communication Standards*, aplicados al informe financiero.
