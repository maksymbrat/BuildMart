import asyncio
import flet as ft

# ─── Color Palette ────────────────────────────────────────────────────────────
PRIMARY = "#1A3C5E"
ACCENT = "#F28C38"
SUCCESS = "#2E7D32"
DANGER = "#C62828"
LIGHT_BG = "#F5F7FA"
CARD_BG = "#FFFFFF"
TEXT_DARK = "#1C2B3A"
TEXT_MUTED = "#6B7C93"
BORDER = "#DDE3EC"

ALIGN_CENTER = ft.Alignment(0, 0)
ALIGN_TOP_LEFT = ft.Alignment(-1, -1)
ALIGN_BOTTOM_RIGHT = ft.Alignment(1, 1)


def theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=PRIMARY, use_material3=True)


def page_bg() -> str:
    return LIGHT_BG


# ft.SizedBox removed in 0.80+ → use gap()
def gap(w=0, h=0) -> ft.Container:
    return ft.Container(width=w or None, height=h or None)


# ─── Typography ───────────────────────────────────────────────────────────────

def h1(text: str, color=TEXT_DARK) -> ft.Text:
    return ft.Text(text, size=28, weight=ft.FontWeight.BOLD, color=color)


def h2(text: str, color=TEXT_DARK) -> ft.Text:
    return ft.Text(text, size=20, weight=ft.FontWeight.W_600, color=color)


def caption(text: str) -> ft.Text:
    return ft.Text(text, size=13, color=TEXT_MUTED)


# ─── Components ───────────────────────────────────────────────────────────────

def card(content, padding=20, bgcolor=CARD_BG, radius=12, shadow=True) -> ft.Container:
    return ft.Container(
        content=content,
        bgcolor=bgcolor,
        border_radius=radius,
        padding=padding,
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=12,
            color=ft.Colors.with_opacity(0.08, "black"),
            offset=ft.Offset(0, 4),
        ) if shadow else None,
    )


def primary_btn(text: str, on_click=None, icon=None, width=None) -> ft.Button:
    return ft.Button(
        content=text,
        icon=icon,
        on_click=on_click,
        width=width,
        bgcolor=ACCENT,
        color="black",
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
    )


def secondary_btn(text: str, on_click=None, icon=None) -> ft.OutlinedButton:
    return ft.OutlinedButton(
        content=text,
        icon=icon,
        on_click=on_click,
        style=ft.ButtonStyle(
            color="black",
            side={"": ft.BorderSide(1.5, PRIMARY)},
            shape=ft.RoundedRectangleBorder(radius=8),
        ),
    )


def danger_btn(text: str, on_click=None, icon=None) -> ft.Button:
    return ft.Button(
        content=text,
        icon=icon,
        on_click=on_click,
        bgcolor=DANGER,
        color="white",
        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=8)),
    )


def text_field(label: str, hint: str = "", password: bool = False,
               value: str = "", width=None, on_change=None) -> ft.TextField:
    return ft.TextField(
        label=label, hint_text=hint,
        password=password, can_reveal_password=password,
        value=value, width=width, on_change=on_change,
        border_color=BORDER, focused_border_color=ACCENT,
        label_style=ft.TextStyle(color="#3D5166", size=13),
        text_style=ft.TextStyle(color=TEXT_DARK, size=14),
        hint_style=ft.TextStyle(color="#9BAAB8", size=13),
        fill_color="#FFFFFF",
        filled=True,
        cursor_color=ACCENT,
        border_radius=8,
    )


def badge(text: str, color=ACCENT) -> ft.Container:
    return ft.Container(
        content=ft.Text(text, size=11, color="white", weight=ft.FontWeight.W_600),
        bgcolor=color,
        border_radius=20,
        padding=ft.Padding.symmetric(horizontal=10, vertical=3),
    )


def status_color(status: str) -> str:
    return {
        "Новий": "#1565C0",
        "В обробці": "#F57F17",
        "Доставляється": "#2E7D32",
        "Виконано": SUCCESS,
        "Повернено": DANGER,
        "Скасовано": TEXT_MUTED,
    }.get(status, TEXT_MUTED)


def snack(page: ft.Page, message: str, error: bool = False):
    page.snack_bar = ft.SnackBar(
        content=ft.Text(message, color="white"),
        bgcolor=DANGER if error else SUCCESS,
        duration=3000,
    )
    page.snack_bar.open = True
    page.update()


def confirm_dialog(page: ft.Page, title: str, message: str, on_confirm):
    dlg = ft.AlertDialog(
        title=ft.Text(title, weight=ft.FontWeight.BOLD),
        content=ft.Text(message),
        actions_alignment=ft.MainAxisAlignment.END,
    )

    def close(_):
        page.pop_dialog()

    def confirm(_):
        page.pop_dialog()
        on_confirm()

    dlg.actions = [
        ft.TextButton(content=ft.Text("Скасувати"), on_click=close),
        danger_btn("Підтвердити", on_click=confirm),
    ]
    page.show_dialog(dlg)


# ─── Navigation helper ────────────────────────────────────────────────────────
# push_route() is async in 0.80+; wrap with asyncio.create_task so sync code works

def nav(page: ft.Page, route: str):
    asyncio.create_task(page.push_route(route))


# ─── Top Navigation Bar ───────────────────────────────────────────────────────

def top_nav(page: ft.Page, state, on_nav) -> ft.Container:
    def go_login(_):    on_nav("/login")
    def go_register(_): on_nav("/register")
    def go_admin(_):    on_nav("/admin")
    def go_client(_):   on_nav("/client")
    def logout(_):
        state.logout()
        on_nav("/catalog")

    if state.current_user is None:
        right = [
            secondary_btn("Увійти", on_click=go_login, icon=ft.Icons.LOGIN),
            gap(w=8),
            primary_btn("Реєстрація", on_click=go_register),
        ]
    elif state.is_admin:
        right = [
            ft.Text(f"👤 {state.current_user['name']}", color="white", size=14),
            gap(w=12),
            primary_btn("Панель адміна", on_click=go_admin,
                        icon=ft.Icons.ADMIN_PANEL_SETTINGS),
            gap(w=8),
            ft.IconButton(ft.Icons.LOGOUT, icon_color="white",
                          tooltip="Вийти", on_click=logout),
        ]
    else:
        cart_count = sum(i["qty"] for i in state.cart)
        right = [
            ft.Text(f"👤 {state.current_user['name']}", color="white", size=14),
            gap(w=12),
            ft.Stack(
                [
                    ft.IconButton(ft.Icons.SHOPPING_CART, icon_color="white",
                                  tooltip="Мій кабінет", on_click=go_client),
                    ft.Container(
                        content=ft.Text(str(cart_count), size=10, color="white",
                                        weight=ft.FontWeight.BOLD),
                        bgcolor=DANGER, border_radius=10,
                        width=18, height=18, alignment=ALIGN_CENTER,
                        right=2, top=2, visible=cart_count > 0,
                    ),
                ],
                width=44, height=44,
            ),
            ft.IconButton(ft.Icons.LOGOUT, icon_color="white",
                          tooltip="Вийти", on_click=logout),
        ]

    return ft.Container(
        content=ft.Row(
            [
                ft.Row([
                    ft.Icon(ft.Icons.CONSTRUCTION, color=ACCENT, size=28),
                    gap(w=6),
                    ft.Text("BuildMart", size=22, weight=ft.FontWeight.BOLD, color="white"),
                    gap(w=4),
                    ft.Text("Будівельні матеріали", size=12,
                            color=ft.Colors.with_opacity(0.7, "white")),
                ]),
                ft.Row(right, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=PRIMARY,
        padding=ft.Padding.symmetric(horizontal=24, vertical=14),
    )
