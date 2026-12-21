import argparse
import calendar
import csv
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Optional

# ==============================================================================
# CONFIGURACIÓN GENERAL
# ==============================================================================
# True: delimitador ';' y decimal ',' en UTF-8 con BOM (carga nativa en Power BI ES)
# False: delimitador ',' y decimal '.' (estándar ISO / Power BI EN-US)
FORMATO_ESPANA = True
# Raíz del repositorio, no el directorio de trabajo: el script escribe siempre
# en dataset_powerbi_taxtech/ salvo que se pase --output.
RAIZ_REPOSITORIO = Path(__file__).resolve().parent.parent
CARPETA_SALIDA = RAIZ_REPOSITORIO / "dataset_powerbi_taxtech"
SEMILLA = 42  # random.seed fija: la misma semilla regenera los 8 CSV byte a byte
FECHA_INICIO = date(2025, 1, 1)
FECHA_FIN_DATOS = date(2026, 11, 30)  # Ejercicio 2026 en curso
FECHA_FIN_CALENDARIO = date(2026, 12, 31)

DELIMITADOR = ";" if FORMATO_ESPANA else ","
MESES_ES = [
    "", "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
]


def fmt_num(valor: float) -> str:
    texto = f"{round(valor, 2):.2f}"
    return texto.replace(".", ",") if FORMATO_ESPANA else texto


def fmt_bool(valor: bool) -> str:
    return "TRUE" if valor else "FALSE"


def guardar_csv(carpeta: Path, nombre: str, cabeceras: list[str], filas: list[list]) -> None:
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / nombre
    with ruta.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=DELIMITADOR)
        writer.writerow(cabeceras)
        writer.writerows(filas)


# ==============================================================================
# 1. CONSTRUCCIÓN DE LAS 5 DIMENSIONES
# ==============================================================================
def construir_dim_calendario() -> list[list]:
    filas = []
    actual = FECHA_INICIO
    while actual <= FECHA_FIN_CALENDARIO:
        trimestre = (actual.month - 1) // 3 + 1
        ultimo_dia = calendar.monthrange(actual.year, actual.month)[1]
        fin_mes = date(actual.year, actual.month, ultimo_dia)
        filas.append([
            actual.isoformat(),
            actual.year,
            trimestre,
            f"{actual.year}-{trimestre}T",
            actual.month,
            MESES_ES[actual.month],
            actual.year * 100 + actual.month,
            fin_mes.isoformat(),
        ])
        actual += timedelta(days=1)
    return filas


def construir_dim_plan_contable() -> list[list]:
    # Estructura alineada con el PGC (RD 1514/2007)
    cuentas = [
        # Balance - Patrimonio Neto y Activo No Corriente
        ("10000001", "100", "1", "Capital social", "Balance", "Patrimonio Neto", 10, -1, False, False),
        ("11300001", "113", "1", "Reservas voluntarias", "Balance", "Patrimonio Neto", 11, -1, False, False),
        ("12900001", "129", "1", "Resultado del ejercicio", "Balance", "Patrimonio Neto", 12, -1, False, False),
        ("21700001", "217", "2", "Equipos para procesos de informacion", "Balance", "Activo No Corriente", 20, 1, False, False),
        ("28170001", "281", "2", "Amortizacion acumulada EPI", "Balance", "Activo No Corriente", 21, 1, False, False),
        # Balance - Deudores, Acreedores y Hacienda Pública
        ("40000001", "400", "4", "Proveedores", "Balance", "Pasivo Corriente", 30, -1, False, False),
        ("41000001", "410", "4", "Acreedores por prestaciones de servicios", "Balance", "Pasivo Corriente", 31, -1, False, False),
        ("43000001", "430", "4", "Clientes", "Balance", "Activo Corriente", 25, 1, False, False),
        ("47200021", "472", "4", "HP IVA soportado 21%", "Balance", "Activo Corriente", 26, 1, False, False),
        ("47200010", "472", "4", "HP IVA soportado 10%", "Balance", "Activo Corriente", 27, 1, False, False),
        ("47700021", "477", "4", "HP IVA repercutido 21%", "Balance", "Pasivo Corriente", 32, -1, False, False),
        # Balance - Tesorería
        ("57200001", "572", "5", "Bancos e instituciones de credito c/c", "Balance", "Efectivo y Equivalentes", 28, 1, False, True),
        # PyG - Ingresos y Gastos de Explotación
        ("70500001", "705", "7", "Prestaciones de servicios Consultoria BI", "PyG", "Importe Neto Cifra de Negocios", 1, 1, True, False),
        ("70500002", "705", "7", "Suscripciones Micro-SaaS y Automatizacion", "PyG", "Importe Neto Cifra de Negocios", 2, 1, True, False),
        ("60700001", "607", "6", "Trabajos realizados por otras empresas", "PyG", "Aprovisionamientos", 3, 1, True, False),
        ("62100001", "621", "6", "Arrendamientos y canones (Cloud y Oficina)", "PyG", "Otros Gastos de Explotacion", 4, 1, True, False),
        ("62300001", "623", "6", "Servicios profesionales independientes", "PyG", "Otros Gastos de Explotacion", 5, 1, True, False),
        ("62800001", "628", "6", "Suministros", "PyG", "Otros Gastos de Explotacion", 6, 1, True, False),
        ("62900001", "629", "6", "Otros servicios y software", "PyG", "Otros Gastos de Explotacion", 7, 1, True, False),
        ("64000001", "640", "6", "Sueldos y salarios", "PyG", "Gastos de Personal", 8, 1, True, False),
        ("64200001", "642", "6", "Seguridad Social a cargo de la empresa", "PyG", "Gastos de Personal", 9, 1, True, False),
        # PyG - Fuera de EBITDA
        ("68100001", "681", "6", "Amortizacion del inmovilizado material", "PyG", "Amortizacion del Inmovilizado", 10, 1, False, False),
    ]
    return [
        [c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], fmt_bool(c[8]), fmt_bool(c[9])]
        for c in cuentas
    ]


def construir_dim_terceros() -> list[list]:
    # NIFs ficticios sintéticos (cumplimiento RGPD)
    return [
        ["TER-000", "00000000T", "Sin Tercero / Operacion Interna", "Ambos", "ES", "Nacional"],
        ["CLI-001", "B15000001", "Industrias Atlanticas SL", "Cliente", "ES", "Nacional"],
        ["CLI-002", "A28000002", "Logistica Noroeste SA", "Cliente", "ES", "Nacional"],
        ["CLI-003", "B08000003", "Distribuciones Cantabricas SL", "Cliente", "ES", "Nacional"],
        ["CLI-004", "B36000004", "Grupo Textil Rias SL", "Cliente", "ES", "Nacional"],
        ["CLI-005", "IE3000005", "Dublin FinTech Solutions Ltd", "Cliente", "IE", "UE-ROI"],
        ["PRV-001", "B28111101", "Cloud Iberia Infraestructuras SL", "Proveedor", "ES", "Nacional"],
        ["PRV-002", "B15111102", "Inmobiliaria Comercial Gallega SL", "Proveedor", "ES", "Nacional"],
        ["PRV-003", "B08111103", "Asesoria y Auditoria Tecnica SL", "Proveedor", "ES", "Nacional"],
        ["PRV-004", "A28111104", "Energia y Telecomunicaciones SA", "Proveedor", "ES", "Nacional"],
        ["PRV-005", "B15111105", "Hosteleria y Eventos Corporativos SL", "Proveedor", "ES", "Nacional"],
    ]


def construir_dim_tipos_iva() -> list[list]:
    tipos = [
        ("IVA_REP_21", "Repercutido", 0.21, "General", "07", "09", 1.00),
        # Entrega intracomunitaria al 0 % (casilla 59). Sí es una operación
        # exenta/no sujeta al tipo general; no confundir con el gasto del art. 96.
        ("IVA_REP_00_UE", "Repercutido", 0.00, "Exento", "59", "00", 1.00),
        ("IVA_SOP_21", "Soportado", 0.21, "General", "28", "29", 1.00),
        ("IVA_SOP_10", "Soportado", 0.10, "General", "28", "29", 1.00),
        # Gasto no deducible (art. 96.Uno.5.º LIVA). El IVA se soporta, pero el
        # derecho a deducir es cero: no es una operación exenta. Ninguna medida
        # DAX filtra por Regimen; la prorrata la marca Porcentaje_Deducible.
        ("IVA_SOP_21_NODED", "Soportado", 0.21, "No deducible", "00", "00", 0.00),
    ]
    return [
        [t[0], t[1], fmt_num(t[2]), t[3], t[4], t[5], fmt_num(t[6])]
        for t in tipos
    ]


def construir_dim_centros_coste() -> list[list]:
    return [
        ["CC-00", "Estructura", "General / Corporativo", "Direccion"],
        ["CC-01", "Consultoria", "Automatizacion y BI Pymes", "Socio Director"],
        ["CC-02", "Producto", "Micro-SaaS Financiero", "Responsable Producto"],
        ["CC-03", "Operaciones", "Administracion y Sistemas", "Controller"],
    ]


# ==============================================================================
# 2. GENERADOR DE HECHOS CON INTEGRIDAD DE PARTIDA DOBLE
# ==============================================================================
def generar_hechos():
    # La semilla vive aquí, no en el import: cada ejecución reproduce el mismo
    # extracto con independencia del directorio de trabajo y del estado del RNG.
    random.seed(SEMILLA)

    diario = []
    vencimientos = []
    libro_iva = []

    asiento_seq = 1
    efecto_seq = 1
    reg_iva_seq = 1
    fac_venta_seq = 1
    fac_compra_seq = 1

    saldos_2025: dict[str, float] = {}

    def agregar_asiento(fecha: date, tipo_asiento: str, apuntes: list[tuple[str, str, str, float, float]]):
        nonlocal asiento_seq
        asiento_id = f"AS-{fecha.year}-{asiento_seq:05d}"
        asiento_seq += 1

        total_debe = round(sum(a[3] for a in apuntes), 2)
        total_haber = round(sum(a[4] for a in apuntes), 2)
        assert abs(total_debe - total_haber) < 0.005, (
            f"Descuadre en {asiento_id}: Debe={total_debe} vs Haber={total_haber}"
        )

        for cuenta, tercero, cc, debe, haber in apuntes:
            d = round(debe, 2)
            h = round(haber, 2)
            diario.append([
                asiento_id,
                fecha.isoformat(),
                cuenta,
                tercero,
                cc,
                fmt_num(d),
                fmt_num(h),
                tipo_asiento,
            ])
            if fecha.year == 2025 and tipo_asiento in ("Apertura", "Normal"):
                saldos_2025[cuenta] = round(saldos_2025.get(cuenta, 0.0) + d - h, 2)

    # --- A. ASIENTO DE APERTURA (2025-01-01) ---
    # Una sola apertura. 2026 no reabre el ejercicio: los saldos continúan.
    # [Saldo Balance Acumulado] parte de la última apertura <= fecha de corte
    # para no duplicar el balance si un ERP real añade la apertura de 2026.
    agregar_asiento(
        date(2025, 1, 1),
        "Apertura",
        [
            ("57200001", "TER-000", "CC-00", 120000.00, 0.00),
            ("21700001", "TER-000", "CC-00", 30000.00, 0.00),
            ("10000001", "TER-000", "CC-00", 0.00, 100000.00),
            ("11300001", "TER-000", "CC-00", 0.00, 50000.00),
        ],
    )

    clientes_nac = ["CLI-001", "CLI-002", "CLI-003", "CLI-004"]
    proveedores = [
        ("PRV-001", "62900001", "CC-02", "IVA_SOP_21", "47200021", 0.21, 1200, 2400),
        ("PRV-002", "62100001", "CC-00", "IVA_SOP_21", "47200021", 0.21, 1800, 1800),
        ("PRV-003", "62300001", "CC-01", "IVA_SOP_21", "47200021", 0.21, 900, 1900),
        ("PRV-004", "62800001", "CC-03", "IVA_SOP_21", "47200021", 0.21, 450, 750),
        ("PRV-005", "62900001", "CC-01", "IVA_SOP_10", "47200010", 0.10, 300, 650),
    ]

    # --- B. OPERATIVA MENSUAL (ENE 2025 - NOV 2026) ---
    meses = [(2025, m) for m in range(1, 13)] + [(2026, m) for m in range(1, 12)]

    for anio, mes in meses:
        # 1. Facturas de Venta (6 nacionales + 1 intracomunitaria al mes)
        for i in range(7):
            dia = min(3 + i * 3, 27)
            f_exp = date(anio, mes, dia)
            fac_num = f"F-{anio}-{fac_venta_seq:04d}"
            fac_venta_seq += 1

            es_ue = (i == 6)
            cliente = "CLI-005" if es_ue else random.choice(clientes_nac)
            es_saas = (i % 2 == 0)
            cuenta_ing = "70500002" if es_saas else "70500001"
            cc = "CC-02" if es_saas else "CC-01"

            factor_crec = 1.15 if anio == 2026 else 1.00
            base = round(random.uniform(3500, 8500) * factor_crec, 2)
            tipo_iva_id = "IVA_REP_00_UE" if es_ue else "IVA_REP_21"
            cuota = 0.00 if es_ue else round(base * 0.21, 2)
            total = round(base + cuota, 2)

            apuntes = [
                ("43000001", cliente, cc, total, 0.00),
                (cuenta_ing, cliente, cc, 0.00, base),
            ]
            if cuota > 0:
                apuntes.append(("47700021", cliente, cc, 0.00, cuota))
            agregar_asiento(f_exp, "Normal", apuntes)

            libro_iva.append([
                f"IVA-{reg_iva_seq:05d}",
                fac_num,
                f_exp.isoformat(),
                f_exp.isoformat(),
                cliente,
                tipo_iva_id,
                cuenta_ing,
                fmt_num(base),
                fmt_num(cuota),
                fmt_num(0.00),
                "Enviado_Verifactu",
            ])
            reg_iva_seq += 1

            f_vto = f_exp + timedelta(days=30)
            forzar_impago_90d = (anio == 2026 and mes in (6, 7) and i == 1)

            if forzar_impago_90d:
                estado = "Impagado"
                f_cobro = ""
                imp_liq = 0.00
            elif f_vto <= FECHA_FIN_DATOS - timedelta(days=15):
                estado = "Liquidado"
                f_cobro_dt = f_vto + timedelta(days=random.randint(0, 8))
                if f_cobro_dt > FECHA_FIN_DATOS:
                    f_cobro_dt = FECHA_FIN_DATOS
                f_cobro = f_cobro_dt.isoformat()
                imp_liq = total
                agregar_asiento(
                    f_cobro_dt,
                    "Normal",
                    [
                        ("57200001", cliente, "CC-00", total, 0.00),
                        ("43000001", cliente, "CC-00", 0.00, total),
                    ],
                )
            else:
                estado = "Pendiente"
                f_cobro = ""
                imp_liq = 0.00

            vencimientos.append([
                f"EF-{efecto_seq:05d}",
                fac_num,
                f_vto.isoformat(),
                f_cobro,
                cliente,
                "Cobro",
                fmt_num(total),
                fmt_num(imp_liq),
                estado,
            ])
            efecto_seq += 1

        # 2. Facturas de Compra / Gastos Operativos
        for idx, (prv, cta_gasto, cc, tipo_iva_id, cta_iva, pct_iva, b_min, b_max) in enumerate(proveedores):
            f_exp = date(anio, mes, 5 + idx * 4)
            fac_num = f"C-{anio}-{fac_compra_seq:04d}"
            fac_compra_seq += 1

            base = round(random.uniform(b_min, b_max), 2)
            cuota = round(base * pct_iva, 2)
            total = round(base + cuota, 2)

            agregar_asiento(
                f_exp,
                "Normal",
                [
                    (cta_gasto, prv, cc, base, 0.00),
                    (cta_iva, prv, cc, cuota, 0.00),
                    ("41000001", prv, cc, 0.00, total),
                ],
            )

            libro_iva.append([
                f"IVA-{reg_iva_seq:05d}",
                fac_num,
                f_exp.isoformat(),
                f_exp.isoformat(),
                prv,
                tipo_iva_id,
                cta_gasto,
                fmt_num(base),
                fmt_num(cuota),
                fmt_num(0.00),
                "Validado_SIF",
            ])
            reg_iva_seq += 1

            f_vto = f_exp + timedelta(days=30)
            if f_vto <= FECHA_FIN_DATOS - timedelta(days=5):
                estado = "Liquidado"
                f_pago = f_vto.isoformat()
                imp_liq = total
                agregar_asiento(
                    f_vto,
                    "Normal",
                    [
                        ("41000001", prv, "CC-00", total, 0.00),
                        ("57200001", prv, "CC-00", 0.00, total),
                    ],
                )
            else:
                estado = "Pendiente"
                f_pago = ""
                imp_liq = 0.00

            vencimientos.append([
                f"EF-{efecto_seq:05d}",
                fac_num,
                f_vto.isoformat(),
                f_pago,
                prv,
                "Pago",
                fmt_num(total),
                fmt_num(imp_liq),
                estado,
            ])
            efecto_seq += 1

        # 3. Nóminas mensuales (sin IVA) y Amortización mensual (fuera de EBITDA)
        ultimo_dia = calendar.monthrange(anio, mes)[1]
        f_fin_mes = date(anio, mes, ultimo_dia)

        agregar_asiento(
            f_fin_mes,
            "Normal",
            [
                ("64000001", "TER-000", "CC-01", 11000.00, 0.00),
                ("64000001", "TER-000", "CC-02", 7000.00, 0.00),
                ("64200001", "TER-000", "CC-01", 3300.00, 0.00),
                ("64200001", "TER-000", "CC-02", 2100.00, 0.00),
                ("57200001", "TER-000", "CC-00", 0.00, 23400.00),
            ],
        )

        agregar_asiento(
            f_fin_mes,
            "Normal",
            [
                ("68100001", "TER-000", "CC-00", 625.00, 0.00),
                ("28170001", "TER-000", "CC-00", 0.00, 625.00),
            ],
        )

        # --- C. REGULARIZACIÓN Y CIERRE DE EJERCICIO 2025 (2025-12-31) ---
        if anio == 2025 and mes == 12:
            apuntes_reg = []
            resultado_2025 = 0.0
            for cta, saldo in sorted(saldos_2025.items()):
                if cta.startswith(("6", "7")) and abs(saldo) > 0.001:
                    if saldo > 0:
                        apuntes_reg.append((cta, "TER-000", "CC-00", 0.00, saldo))
                        resultado_2025 -= saldo
                    else:
                        apuntes_reg.append((cta, "TER-000", "CC-00", abs(saldo), 0.00))
                        resultado_2025 += abs(saldo)

            resultado_2025 = round(resultado_2025, 2)
            if resultado_2025 >= 0:
                apuntes_reg.append(("12900001", "TER-000", "CC-00", 0.00, resultado_2025))
            else:
                apuntes_reg.append(("12900001", "TER-000", "CC-00", abs(resultado_2025), 0.00))
            agregar_asiento(date(2025, 12, 31), "Regularizacion", apuntes_reg)

            saldos_cierre = {k: v for k, v in saldos_2025.items() if k[0] in ("1", "2", "3", "4", "5")}
            saldos_cierre["12900001"] = round(saldos_cierre.get("12900001", 0.0) - resultado_2025, 2)

            apuntes_cierre = []
            for cta, saldo in sorted(saldos_cierre.items()):
                if abs(saldo) > 0.001:
                    if saldo > 0:
                        apuntes_cierre.append((cta, "TER-000", "CC-00", 0.00, saldo))
                    else:
                        apuntes_cierre.append((cta, "TER-000", "CC-00", abs(saldo), 0.00))
            agregar_asiento(date(2025, 12, 31), "Cierre", apuntes_cierre)

    # ==========================================================================
    # 3. INYECCIÓN DE 2 DESCUADRES INTENCIONADOS DE IVA (CASOS DE AUDITORÍA)
    # ==========================================================================
    # ERROR 1 (2026-3T): Factura emitida contabilizada en Diario (477 = +420,00 €),
    # pero OMITIDA en Fact_LibroIVA -> Descuadre IVA Repercutido = +420,00 €
    agregar_asiento(
        date(2026, 9, 18),
        "Normal",
        [
            ("43000001", "CLI-001", "CC-01", 2420.00, 0.00),
            ("70500001", "CLI-001", "CC-01", 0.00, 2000.00),
            ("47700021", "CLI-001", "CC-01", 0.00, 420.00),
        ],
    )

    # ERROR 2 (2026-4T): Factura recibida contabilizada como IVA deducible en 472 (+189,00 €),
    # pero clasificada en LibroIVA como gasto NO DEDUCIBLE (art. 96.Uno.5 LIVA, 0%)
    # -> Descuadre IVA Soportado = +189,00 €
    agregar_asiento(
        date(2026, 10, 22),
        "Normal",
        [
            ("62900001", "PRV-005", "CC-01", 900.00, 0.00),
            ("47200021", "PRV-005", "CC-01", 189.00, 0.00),
            ("41000001", "PRV-005", "CC-01", 0.00, 1089.00),
        ],
    )
    libro_iva.append([
        f"IVA-{reg_iva_seq:05d}",
        "C-2026-ERR-96",
        "2026-10-22",
        "2026-10-22",
        "PRV-005",
        "IVA_SOP_21_NODED",
        "62900001",
        fmt_num(900.00),
        fmt_num(189.00),
        fmt_num(0.00),
        "Validado_SIF",
    ])

    return diario, vencimientos, libro_iva


# ==============================================================================
# 4. VALIDACIÓN (PARTIDA DOBLE, RÉGIMEN FISCAL Y CONCILIACIÓN 303)
# ==============================================================================
def _centimos(texto: str) -> int:
    """Convierte un importe ya formateado ('420,00') a céntimos enteros."""
    return int(round(float(texto.replace(",", ".")) * 100))


def _periodo_303(iso_fecha: str) -> str:
    anio, mes, _dia = iso_fecha.split("-")
    trimestre = (int(mes) - 1) // 3 + 1
    return f"{anio}-{trimestre}T"


def validar_dataset(
    dim_ter: list[list],
    dim_iva: list[list],
    fact_diario: list[list],
    fact_iva: list[list],
) -> None:
    """Comprueba el extracto antes de escribir los CSV.

    Replica la lógica de las medidas de descuadre: cuota 477/472 del diario
    (sin regularización ni cierre) frente al libro por fecha de expedición,
    aplicando Porcentaje_Deducible solo al IVA soportado.
    """
    debe_global = 0
    haber_global = 0
    por_asiento: dict[str, list[int]] = {}
    for asiento, _fecha, cuenta, _tercero, _cc, debe, haber, _tipo in fact_diario:
        d = _centimos(debe)
        h = _centimos(haber)
        debe_global += d
        haber_global += h
        acum = por_asiento.setdefault(asiento, [0, 0])
        acum[0] += d
        acum[1] += h
        if cuenta[:3] in {"472", "477"} and d and h:
            raise AssertionError(f"{asiento}: apunte de IVA con debe y haber a la vez")

    assert debe_global == haber_global, (
        f"Partida doble global descuadrada: Debe={debe_global} Haber={haber_global} centimos"
    )
    for asiento, (debe, haber) in por_asiento.items():
        assert debe == haber, f"Partida doble descuadrada en {asiento}: {debe} vs {haber}"

    regimen = {fila[0]: fila[3] for fila in dim_iva}
    assert regimen["IVA_SOP_21_NODED"] == "No deducible"
    assert regimen["IVA_REP_00_UE"] == "Exento"
    nifs = {fila[0]: fila[1] for fila in dim_ter}
    assert nifs["CLI-001"] == "B15000001"
    assert nifs["PRV-005"] == "B15111105"

    # La factura omitida no tiene registro en el libro; el gasto del art. 96 sí.
    assert not any(
        fila[2] == "2026-09-18" and fila[4] == "CLI-001" for fila in fact_iva
    ), "La anomalia de 2026-3T no debe estar en Fact_LibroIVA"
    fila_96 = next(fila for fila in fact_iva if fila[1] == "C-2026-ERR-96")
    assert fila_96[4] == "PRV-005" and fila_96[5] == "IVA_SOP_21_NODED"
    assert _centimos(fila_96[8]) == 18900

    meta_iva = {fila[0]: (fila[1], _centimos(fila[6]) / 100) for fila in dim_iva}
    rep_cont: dict[str, int] = {}
    sop_cont: dict[str, int] = {}
    for _asiento, fecha, cuenta, _tercero, _cc, debe, haber, tipo in fact_diario:
        if tipo in {"Regularizacion", "Cierre"}:
            continue
        periodo = _periodo_303(fecha)
        subgrupo = cuenta[:3]
        if subgrupo == "477":
            rep_cont[periodo] = rep_cont.get(periodo, 0) + _centimos(haber) - _centimos(debe)
        elif subgrupo == "472":
            sop_cont[periodo] = sop_cont.get(periodo, 0) + _centimos(debe) - _centimos(haber)

    rep_lib: dict[str, int] = {}
    sop_lib: dict[str, int] = {}
    for fila in fact_iva:
        periodo = _periodo_303(fila[2])  # Fecha_Expedicion, relación activa del modelo
        tipo_op, pct = meta_iva[fila[5]]
        cuota = _centimos(fila[8])
        if tipo_op == "Repercutido":
            rep_lib[periodo] = rep_lib.get(periodo, 0) + cuota
        elif tipo_op == "Soportado":
            sop_lib[periodo] = sop_lib.get(periodo, 0) + int(round(cuota * pct))

    periodos = [f"{anio}-{trimestre}T" for anio in (2025, 2026) for trimestre in (1, 2, 3, 4)]
    print("Conciliacion Modelo 303 (tolerancia 0,00 EUR; centimos):")
    for periodo in periodos:
        descuadre_rep = rep_cont.get(periodo, 0) - rep_lib.get(periodo, 0)
        descuadre_sop = sop_cont.get(periodo, 0) - sop_lib.get(periodo, 0)
        esperado_rep = 42000 if periodo == "2026-3T" else 0
        esperado_sop = 18900 if periodo == "2026-4T" else 0
        print(
            f"  {periodo}  repercutido {descuadre_rep / 100:8.2f}"
            f"  soportado {descuadre_sop / 100:8.2f}"
        )
        assert descuadre_rep == esperado_rep and descuadre_sop == esperado_sop, (
            f"{periodo}: rep {descuadre_rep} (esperado {esperado_rep}), "
            f"sop {descuadre_sop} (esperado {esperado_sop})"
        )


# ==============================================================================
# 5. EXPORTACIÓN Y RESUMEN DE CONTROL EN CONSOLA
# ==============================================================================
def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Genera 8 CSV sintéticos para el modelo Power BI de Tax Tech "
            "(UTF-8 con BOM, delimitador ';' y coma decimal). "
            f"Semilla fija: random.seed({SEMILLA})."
        )
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help=(
            "Carpeta de salida. Por defecto, dataset_powerbi_taxtech en la raíz "
            "del repositorio, con independencia del directorio de trabajo."
        ),
    )
    return parser


def resolver_carpeta_salida(output: Optional[Path]) -> Path:
    if output is None:
        return CARPETA_SALIDA
    return output.expanduser().resolve()


def main(argv: Optional[list[str]] = None) -> None:
    args = construir_parser().parse_args(argv)
    carpeta = resolver_carpeta_salida(args.output)

    dim_cal = construir_dim_calendario()
    dim_pgc = construir_dim_plan_contable()
    dim_ter = construir_dim_terceros()
    dim_iva = construir_dim_tipos_iva()
    dim_cc = construir_dim_centros_coste()
    fact_diario, fact_vto, fact_iva = generar_hechos()
    validar_dataset(dim_ter, dim_iva, fact_diario, fact_iva)

    guardar_csv(
        carpeta,
        "Dim_Calendario.csv",
        ["Fecha", "Año", "Trimestre_Num", "Periodo_303", "Mes_Num", "Mes_Nombre", "AñoMes", "Fin_De_Mes"],
        dim_cal,
    )
    guardar_csv(
        carpeta,
        "Dim_PlanContable.csv",
        ["Cuenta_ID", "Subgrupo_3d", "Grupo_1d", "Descripcion", "Bloque_EEFF", "Epigrafe_EEFF",
         "Orden_EEFF", "Signo_Presentacion", "Es_EBITDA", "Es_Tesoreria"],
        dim_pgc,
    )
    guardar_csv(
        carpeta,
        "Dim_Terceros.csv",
        ["Tercero_ID", "NIF_CIF", "Razon_Social", "Tipo_Tercero", "Pais_ISO", "Zona_Fiscal"],
        dim_ter,
    )
    guardar_csv(
        carpeta,
        "Dim_TiposIVA.csv",
        ["TipoIVA_ID", "Tipo_Operacion", "Tipo_Impositivo", "Regimen",
         "Casilla_303_Base", "Casilla_303_Cuota", "Porcentaje_Deducible"],
        dim_iva,
    )
    guardar_csv(
        carpeta,
        "Dim_CentrosCoste.csv",
        ["CC_ID", "Departamento", "Linea_Negocio", "Responsable"],
        dim_cc,
    )
    guardar_csv(
        carpeta,
        "Fact_Diario.csv",
        ["Asiento_ID", "Fecha_Asiento", "Cuenta_ID", "Tercero_ID", "CC_ID", "Debe", "Haber", "Tipo_Asiento"],
        fact_diario,
    )
    guardar_csv(
        carpeta,
        "Fact_Vencimientos.csv",
        ["Efecto_ID", "Factura_Num", "Fecha_Vencimiento", "Fecha_Cobro_Pago", "Tercero_ID",
         "Tipo_Flujo", "Importe_Nominal", "Importe_Liquidado", "Estado"],
        fact_vto,
    )
    guardar_csv(
        carpeta,
        "Fact_LibroIVA.csv",
        ["RegistroIVA_ID", "Factura_Num", "Fecha_Expedicion", "Fecha_Operacion", "Tercero_ID",
         "TipoIVA_ID", "Cuenta_Base_ID", "Base_Imponible", "Cuota_IVA", "Cuota_RE", "Estado_SIF_Verifactu"],
        fact_iva,
    )

    print(f"Dataset generado con exito en: {carpeta}")
    print(f"  - Dim_Calendario:    {len(dim_cal)} filas")
    print(f"  - Dim_PlanContable:  {len(dim_pgc)} filas")
    print(f"  - Dim_Terceros:      {len(dim_ter)} filas")
    print(f"  - Dim_TiposIVA:      {len(dim_iva)} filas")
    print(f"  - Dim_CentrosCoste:  {len(dim_cc)} filas")
    print(f"  - Fact_Diario:       {len(fact_diario)} apuntes (partida doble validada con assert)")
    print(f"  - Fact_Vencimientos: {len(fact_vto)} efectos")
    print(f"  - Fact_LibroIVA:     {len(fact_iva)} registros")
    print("\nCasos de auditoria inyectados para validar medidas DAX:")
    print("  1) 2026-3T (18/09/2026, CLI-001 / B15000001): Descuadre IVA Repercutido = +420,00 EUR")
    print("  2) 2026-4T (22/10/2026, PRV-005 / B15111105): Descuadre IVA Soportado   = +189,00 EUR")


if __name__ == "__main__":
    main()
