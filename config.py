from pathlib import Path
import os
import secrets

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "database" / "autoassembly.db"
SECRET_KEY = os.environ.get("AUTOASSEMBLY_SECRET_KEY") or secrets.token_hex(32)

MODULOS = {
    1: "Core & Configuración Central",
    2: "Operaciones & Procesos de Negocio",
    3: "Telemetría & Monitoreo en Tiempo Real",
    4: "Logística, Kardex & Inventarios",
    5: "Gestión de Usuarios & Control de Accesos",
    6: "Auditoría & Trazabilidad Transaccional",
    7: "Planificación & Programación Operativa",
    8: "Mantenimiento Preventivo & Correctivo",
    9: "Calidad, Inocuidad & Seguridad HSEQ",
    10: "Finanzas Operativas & Costeo Analítico",
    11: "Gestión de Proveedores & Compras",
    12: "CRM, Venta & Atención a Clientes",
    13: "Integración de Sensores IoT & Dispositivos",
    14: "Gestión Documental & Expedientes Digitales",
    15: "Automatización de Flujos de Trabajo",
    16: "Facturación Electrónica & Impuestos",
    17: "Generación de Reportes PDF Administrativos",
    18: "Impresión Térmica ESC/POS & Vouchers",
    19: "Trazabilidad QR & Validación Criptográfica",
    20: "Analytics, Dashboards & Exportación",
}

REPORTES = {
    1: "Consolidado Ejecutivo Diario",
    2: "Trazabilidad & Auditoría Operativa",
    3: "Balance Físico & Inventario Kardex",
    4: "Control HSEQ, Alertas e Incidencias",
    5: "Certificado de Cumplimiento & Calidad",
    6: "Estado Financiero & Costeo Analítico",
    7: "Monitoreo IoT & Rendimiento de Equipos",
    8: "Resumen de Despacho & Movimientos",
    9: "Liquidación de Tasas, Comisiones & Servicios",
    10: "Resumen Consolidado de KPI & Analytics",
}

ESTADOS = ["Activo", "Pendiente", "En proceso", "En revisión", "Finalizado", "Inactivo"]
