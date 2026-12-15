"""Contenido editable de la landing comercial.

Mantener estos datos fuera de las plantillas permite sumar servicios, planes y
casos de estudio sin duplicar estructura HTML.
"""

SERVICE_OFFERS = (
    {
        "slug": "web-negocios",
        "form_value": "pagina-web",
        "title": "Web para Negocios",
        "label": "Puesta en marcha",
        "price": "Desde $200.000 CLP",
        "description": (
            "Puesta en marcha para mostrar tu negocio, tus servicios o productos y "
            "facilitar que tus clientes puedan encontrarte y escribirte por WhatsApp."
        ),
        "includes": (
            "Diseño responsive y hasta 5 secciones",
            "Contacto, WhatsApp, Google Maps y redes sociales",
            "Dominio, SSL, SEO básico y publicación",
        ),
        "featured": True,
    },
    {
        "slug": "web-funcionalidades",
        "form_value": "web-funcionalidades",
        "title": "Web + Funcionalidades",
        "price": "Desde $390.000 CLP",
        "description": (
            "Para negocios que necesitan algo más que una página informativa, "
            "como reservas con calendario, catálogo o pagos online."
        ),
        "includes": (
            "Reservas, formularios, catálogo o pedidos",
            "Panel administrativo, clientes y horarios",
            "Correos automáticos, integraciones y automatizaciones",
        ),
    },
    {
        "slug": "sistemas-medida",
        "form_value": "sistema-personalizado",
        "title": "Sistemas a Medida",
        "price": "Desde $600.000 CLP",
        "description": (
            "Plataformas adaptadas a los procesos específicos de una empresa, "
            "pensadas para ordenar la operación y dar visibilidad al negocio."
        ),
        "includes": (
            "Clientes, pacientes, reservas o inventario",
            "CRM, dashboards, reportes y plataformas internas",
            "APIs, integraciones y automatizaciones",
        ),
    },
)

OFFER_BREAKDOWN = (
    {
        "title": "Puesta en marcha",
        "summary": (
            "Tu web base publicada (Web para Negocios): diseño responsive hasta "
            "5 secciones, contacto, WhatsApp, Google Maps, redes sociales, "
            "dominio, SSL, SEO básico y publicación."
        ),
    },
    {
        "title": "Mantención mensual (opcional)",
        "summary": (
            "No es obligatoria. Cubre hosting, SSL, backups, monitoreo, "
            "actualizaciones y soporte o modificaciones menores según el plan elegido."
        ),
        "link_href": "#mantencion",
        "link_label": "Ver planes de mantención",
    },
    {
        "title": "Qué se cotiza aparte",
        "summary": (
            "Nuevas funcionalidades, modificaciones mayores y ampliaciones como "
            "reservas y agenda, catálogo o ecommerce, pagos online (como Webpay), "
            "panel administrativo, automatizaciones o sistemas a medida."
        ),
    },
)

CAPABILITIES = (
    "Reservas y agenda",
    "Gestión de clientes",
    "Gestión de pacientes",
    "Panel administrativo",
    "Catálogo de productos",
    "Ecommerce",
    "Pagos online (Webpay)",
    "Reportes y dashboards",
    "Automatizaciones",
    "APIs e integraciones",
    "Emails automáticos",
    "Usuarios, roles y permisos",
)

MAINTENANCE_PLANS = (
    {
        "slug": "basica",
        "name": "Mantención Básica",
        "price": "$20.000 CLP",
        "period": "/ mes",
        "items": (
            "Hosting y SSL",
            "Backups y monitoreo",
            "Actualizaciones",
            "Hasta 30 minutos mensuales de pequeñas modificaciones",
        ),
    },
    {
        "slug": "negocio",
        "name": "Mantención Negocio",
        "price": "$35.000 CLP",
        "period": "/ mes",
        "recommended": True,
        "items": (
            "Hosting, SSL, backups y monitoreo",
            "Soporte y revisión del sitio",
            "Hasta 1 hora mensual de modificaciones menores",
        ),
    },
    {
        "slug": "sistemas",
        "name": "Mantención de Sistemas",
        "price": "Desde $60.000 CLP",
        "period": "/ mes",
        "items": (
            "Hosting, servidor y base de datos",
            "Backups y monitoreo",
            "Soporte y corrección de errores",
            "Mantención técnica de la plataforma",
        ),
    },
)

PROCESS_STEPS = (
    {
        "number": "01",
        "title": "Cuéntame tu idea",
        "description": "Conversamos sobre tu negocio y el problema que necesitas resolver.",
        "detail": "Revisamos qué servicios muestras hoy, cómo te encuentran tus clientes y qué quieres facilitar desde tu web.",
    },
    {
        "number": "02",
        "title": "Propuesta",
        "description": "Definimos alcance, funcionalidades, precio y plazo.",
        "detail": "Queda por escrito qué entra en la puesta en marcha, si sumas mantención opcional y qué quedaría para una etapa posterior.",
    },
    {
        "number": "03",
        "title": "Desarrollo",
        "description": "Construyo la solución y podrás revisar avances relevantes.",
        "detail": "Ves la página funcionando en celular y escritorio para ajustar textos, servicios y orden antes de salir en vivo.",
    },
    {
        "number": "04",
        "title": "Publicación",
        "description": "Probamos el proyecto y lo dejamos funcionando.",
        "detail": "Verificamos enlaces, velocidad, dominio, certificado SSL y experiencia móvil antes de dejar tu web publicada.",
    },
    {
        "number": "05",
        "title": "Soporte",
        "description": "Si lo necesitas, puedo continuar administrando y manteniendo la plataforma.",
        "detail": "Puedes quedarte solo con la puesta en marcha o sumar un plan de mantención mensual opcional cuando lo prefieras.",
    },
)

# Puntos verificables de experiencia aplicada en producción para respaldar «Sobre mí».
ABOUT_HIGHLIGHTS = (
    {
        "title": "Interfaces en producción",
        "text": (
            "Desarrollo FrontEnd de Ruta del Vino dentro de una plataforma de turismo "
            "y reservas en Chile, con foco en claridad visual y navegación móvil."
        ),
    },
    {
        "title": "Webpay, reservas y compra segura",
        "text": (
            "Integración de pasarela Webpay en el marketplace de Ruta de Casablanca, "
            "calendario flexible de tours y resguardo del flujo de compra."
        ),
    },
    {
        "title": "Soporte TI en operación real",
        "text": (
            "Diagnóstico y atención de incidencias técnicas a clientes en producción, "
            "la misma experiencia detrás de la mantención mensual opcional."
        ),
    },
)

# Ejemplos ilustrativos para el simulador interactivo en portada.
# Ninguno corresponde a un cliente real.
PREVIEW_PRESETS = (
    {
        "id": "taller",
        "tab_label": "Taller bicis",
        "shop_name": "Taller de Bicicletas de Barrio",
        "domain": "tallerbicis.cl",
        "meta": "Servicios, horarios y ubicación en Google Maps",
        "qr_hint": "Código QR en el taller",
        "services": (
            {
                "name": "Mantención general",
                "tag": "Limpieza, ajuste y lubricación",
            },
            {
                "name": "Ajuste de frenos y cambios",
                "tag": "Calibración y revisión en taller",
            },
            {
                "name": "Centrado de ruedas",
                "tag": "Alineación y tensión de rayos",
            },
        ),
    },
    {
        "id": "barberia",
        "tab_label": "Barbería",
        "shop_name": "Barbería de Barrio",
        "domain": "barberiabarrio.cl",
        "meta": "Servicios, horarios de atención y cómo llegar",
        "qr_hint": "Código QR en vitrina o espejo",
        "services": (
            {
                "name": "Corte de pelo",
                "tag": "Clásico o degradado con terminaciones",
            },
            {
                "name": "Perfilado de barba",
                "tag": "Diseño, toalla y terminación",
            },
            {
                "name": "Corte + barba",
                "tag": "Sesión completa en el local",
            },
        ),
    },
    {
        "id": "panaderia",
        "tab_label": "Panadería",
        "shop_name": "Panadería y Pastelería Local",
        "domain": "panaderialocal.cl",
        "meta": "Especialidades, horarios y pedidos directos",
        "qr_hint": "Código QR en mesón o bolsa",
        "services": (
            {
                "name": "Tortas a pedido",
                "tag": "Consulta sabores y porciones disponibles",
            },
            {
                "name": "Pan de masa madre",
                "tag": "Horneado diario y retiro en local",
            },
            {
                "name": "Pedidos para eventos",
                "tag": "Cóctel dulce y salado a coordinación",
            },
        ),
    },
    {
        "id": "turismo",
        "tab_label": "Turismo",
        "shop_name": "Experiencias y Tours del Valle",
        "domain": "toursdelvalle.cl",
        "meta": "Recorridos, horarios disponibles y reservas",
        "qr_hint": "Código QR en recepción o folleto",
        "services": (
            {
                "name": "Tour guiado y degustación",
                "tag": "Consulta horarios y cupos por fecha",
            },
            {
                "name": "Recorrido privado",
                "tag": "Atención coordinada para grupos",
            },
            {
                "name": "Reserva para fin de semana",
                "tag": "Disponibilidad y ubicación en Maps",
            },
        ),
    },
)

# Experiencia verificable en producción y ejemplos ilustrativos mostrados en Casos.
# Los ejemplos ficticios se marcan explícitamente con `is_illustrative=True`.
CASE_STUDIES = (
    {
        "slug": "turismo-reservas-produccion",
        "is_illustrative": False,
        "badge": "Experiencia en producción · Turismo y reservas",
        "type": "E-commerce, reservas y pagos en Chile",
        "name": "Ruta del Vino y Ruta de Casablanca",
        "description": (
            "Trabajo en producción dentro de una plataforma de turismo y reservas en Chile: "
            "desarrollo FrontEnd para Ruta del Vino, integración de Webpay en el marketplace "
            "de Ruta de Casablanca, calendario flexible de tours y resguardo del flujo de compra."
        ),
        "details": (
            {
                "label": "Contexto",
                "text": (
                    "Experiencias turísticas y vitivinícolas en Chile que necesitan mostrar su "
                    "oferta con claridad, gestionar disponibilidad por fechas y cobrar online sin fricción."
                ),
            },
            {
                "label": "Qué desarrollé",
                "text": (
                    "FrontEnd moderno y funcional para Ruta del Vino, integración de pasarela de pagos "
                    "Webpay en el marketplace de Ruta de Casablanca, calendario flexible para creación "
                    "de tours y mejoras para resguardar el flujo de compra."
                ),
            },
            {
                "label": "Qué aporta a tu negocio",
                "text": (
                    "Experiencia práctica cuidando interfaces públicas, agendas, pagos online y "
                    "soporte TI en producción — la misma base aplicada a tu web o sistema."
                ),
            },
        ),
        "flow_scenes": (
            {
                "step": "1",
                "title": "Ruta del Vino",
                "caption": "FrontEnd moderno y funcional en producción.",
                "summary": (
                    "Desarrollo de la interfaz pública orientada a que los visitantes recorran la oferta "
                    "con claridad visual desde celular y escritorio."
                ),
            },
            {
                "step": "2",
                "title": "Ruta de Casablanca",
                "caption": "Integración de pasarela Webpay en marketplace.",
                "summary": (
                    "Integración de Webpay y resguardo del flujo de compra para que las reservas "
                    "y pagos online operen con seguridad en producción."
                ),
            },
            {
                "step": "3",
                "title": "Calendario y soporte",
                "caption": "Creación flexible de tours y soporte TI real.",
                "summary": (
                    "Sistema de calendario flexible para administrar disponibilidad de tours "
                    "junto a soporte técnico directo a clientes en operación."
                ),
            },
        ),
        "note": (
            "Experiencia desarrollada como parte de equipo en una plataforma de turismo y reservas en producción."
        ),
    },
    {
        "slug": "taller-bicicletas-ejemplo",
        "is_illustrative": True,
        "badge": "Ejemplo ilustrativo · No es un cliente real",
        "type": "Negocio local · Taller de bicicletas",
        "name": "Taller de Bicicletas de Barrio",
        "description": (
            "Ejemplo ilustrativo para mostrar cómo una puesta en marcha simple "
            "permite que un negocio local informe sus servicios y reciba consultas "
            "directas por WhatsApp."
        ),
        "details": (
            {
                "label": "Escenario",
                "text": (
                    "Quienes pasan por el local o buscan en internet no tienen claro "
                    "qué servicios ofrece el taller, en qué horario atiende ni cómo escribir directo."
                ),
            },
            {
                "label": "Qué incluye la web",
                "text": (
                    "Página pensada para celular con lista clara de servicios del taller, "
                    "ubicación en Google Maps, horarios y botón directo a WhatsApp."
                ),
            },
            {
                "label": "Recorrido del cliente",
                "text": (
                    "El cliente escanea el código QR en el local o tarjeta, consulta "
                    "los servicios desde su celular y escribe por WhatsApp para cotizar."
                ),
            },
        ),
        "flow": ("Escanea el QR", "Consulta servicios", "Escribe por WhatsApp"),
        "flow_scenes": (
            {
                "step": "1",
                "title": "Escanea el QR",
                "caption": "En la vitrina, el mesón o una tarjeta de visita.",
                "summary": "El cliente apunta con la cámara de su celular y abre la web al instante, sin descargar ninguna aplicación.",
            },
            {
                "step": "2",
                "title": "Consulta servicios",
                "caption": "Información clara adaptada a pantalla móvil.",
                "summary": "Ve qué reparaciones hace el taller, los horarios de atención y cómo llegar por Google Maps sin tener que preguntar lo básico.",
            },
            {
                "step": "3",
                "title": "Escribe por WhatsApp",
                "caption": "Consulta directa y ordenada para el dueño.",
                "summary": "Toca el botón de WhatsApp del taller indicando el servicio que necesita, listo para coordinar atención.",
            },
        ),
        "note": (
            "Ejemplo ilustrativo para mostrar el funcionamiento; no corresponde a un cliente real."
        ),
    },
)

# Se publica automáticamente en la sección de casos solo cuando
# `SERVICES_DIGITALSTORE_DEMO_URL` tiene una URL http/https válida.
DIGITALSTORE_DEMO = {
    "slug": "digitalstore-demo",
    "is_illustrative": False,
    "badge": "Demo navegable",
    "type": "Tienda y catálogo web",
    "name": "DigitalStore",
    "description": (
        "Demo pública disponible para revisar en vivo cómo se organiza una web "
        "para mostrar productos y facilitar el contacto desde celular y escritorio."
    ),
    "details": (
        {
            "label": "Qué puedes revisar",
            "text": (
                "Navegación clara, presentación de catálogo y respuesta visual en "
                "pantallas móviles y de escritorio."
            ),
        },
    ),
    "demo_label": "Ver demo",
}

SERVICE_OPTIONS = (
    ("pagina-web", "Página web"),
    ("web-funcionalidades", "Web con funcionalidades"),
    ("sistema-personalizado", "Sistema personalizado"),
    ("mantencion", "Mantención"),
    ("otro", "Otro"),
)
