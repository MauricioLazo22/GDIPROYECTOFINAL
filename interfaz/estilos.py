# interfaz/estilos.py

from tkinter import ttk


def configurar_estilos(root):
    """
    Configura todos los estilos globales de la aplicación
    usando un tema oscuro similar al de la segunda captura.
    """

    style = ttk.Style(root)

    # Tema base
    try:
        style.theme_use("clam")
    except Exception:
        pass

    # Paleta oscura
    COLOR_BG = "#020617"          # fondo principal
    COLOR_PANEL = "#020617"       # paneles
    COLOR_NAV = "#020617"         # barra superior / navegación
    COLOR_CARD = "#020617"        # "cards" del contenido
    COLOR_PRIMARY = "#2563eb"     # azul botones
    COLOR_PRIMARY_HOVER = "#1d4ed8"
    COLOR_TEXT = "#e5e7eb"        # texto principal (casi blanco)
    COLOR_TEXT_SOFT = "#9ca3af"   # texto suave

    # Frame raíz de toda la app
    style.configure("App.TFrame", background=COLOR_BG)

    # Paneles de contenido
    style.configure("Content.TFrame", background=COLOR_BG)
    style.configure("Nav.TFrame", background=COLOR_NAV)

    # Cards (contenedores del dashboard / otras pantallas)
    style.configure(
        "Card.TFrame",
        background=COLOR_CARD,
        relief="flat",
        borderwidth=0,
    )

    # Títulos
    style.configure(
        "Title.TLabel",
        background=COLOR_NAV,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 13, "bold"),
    )

    style.configure(
        "Subtitle.TLabel",
        background=COLOR_NAV,
        foreground=COLOR_TEXT_SOFT,
        font=("Segoe UI", 10),
    )

    style.configure(
        "SectionTitle.TLabel",
        background=COLOR_BG,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 14, "bold"),
    )

    style.configure(
        "SectionSubtitle.TLabel",
        background=COLOR_BG,
        foreground=COLOR_TEXT_SOFT,
        font=("Segoe UI", 9),
    )

    style.configure(
        "Body.TLabel",
        background=COLOR_BG,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 10),
    )

    # Labels dentro de cards
    style.configure(
        "CardTitle.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 12, "bold"),
    )
    style.configure(
        "CardSubtitle.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT_SOFT,
        font=("Segoe UI", 9),
    )
    style.configure(
        "CardText.TLabel",
        background=COLOR_CARD,
        foreground=COLOR_TEXT,
        font=("Segoe UI", 10),
    )

    # Logo en barra superior
    style.configure(
        "NavLogo.TLabel",
        background=COLOR_NAV,
    )

    # Botones de navegación
    style.configure(
        "Nav.TButton",
        font=("Segoe UI", 10, "bold"),
        padding=(14, 6),
        background="#111827",
        foreground=COLOR_TEXT,
        borderwidth=0,
    )
    style.map(
        "Nav.TButton",
        background=[
            ("active", "#1f2937"),
            ("pressed", "#1f2937"),
        ],
        foreground=[
            ("active", COLOR_TEXT),
            ("pressed", COLOR_TEXT),
        ],
    )

    # Botón primario (por ejemplo "Actualizar datos", guardar, etc.)
    style.configure(
        "Primary.TButton",
        font=("Segoe UI", 10, "bold"),
        padding=(12, 6),
        background=COLOR_PRIMARY,
        foreground="white",
        borderwidth=0,
    )
    style.map(
        "Primary.TButton",
        background=[
            ("active", COLOR_PRIMARY_HOVER),
            ("pressed", COLOR_PRIMARY_HOVER),
        ]
    )

    # Treeview oscuro
    style.configure(
        "Treeview",
        font=("Segoe UI", 9),
        rowheight=22,
        background="#020617",
        fieldbackground="#020617",
        foreground=COLOR_TEXT,
        bordercolor="#020617",
    )
    style.configure(
        "Treeview.Heading",
        font=("Segoe UI", 9, "bold"),
        background="#111827",
        foreground=COLOR_TEXT,
    )
