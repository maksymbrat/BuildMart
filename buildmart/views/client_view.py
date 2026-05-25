import flet as ft
from buildmart.models import create_order, get_user_orders, process_return
from .theme import (
    card, primary_btn, secondary_btn, danger_btn,
    h1, h2, caption, top_nav, snack,
    ACCENT, PRIMARY, TEXT_DARK, TEXT_MUTED, BORDER,
    LIGHT_BG, DANGER, status_color, badge, gap,
)


def client_view(page: ft.Page, state, on_nav) -> ft.View:
    if not state.is_client:
        on_nav("/login")
        return ft.View(route = "/client",
                       controls=[])

    # Вміст поточної вкладки
    tab_content = ft.Column(expand=True)

    # ── Cart ──────────────────────────────────────────────────────────────────

    def build_cart():
        if not state.cart:
            return ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.SHOPPING_CART_OUTLINED, size=64, color=TEXT_MUTED),
                    ft.Text("Кошик порожній", size=18, color=TEXT_MUTED),
                    gap(h=12),
                    secondary_btn("Перейти до каталогу",
                                  on_click=lambda _: on_nav("/catalog"),
                                  icon=ft.Icons.STORE),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                alignment=ft.Alignment(0, 0), expand=True,
            )

        rows = []
        for item in state.cart:
            qty_field = ft.TextField(
                value=str(item["qty"]), width=60,
                text_align=ft.TextAlign.CENTER,
                border_radius=6, border_color=BORDER,
            )

            def make_update(i, qf):
                def update(_):
                    try:
                        q = int(qf.value)
                        if q < 1: raise ValueError
                        i["qty"] = q
                        refresh()
                    except ValueError:
                        snack(page, "Введіть коректну кількість", error=True)
                return update

            def make_remove(pid):
                def remove(_):
                    state.remove_from_cart(pid)
                    snack(page, "Товар видалено")
                    refresh()
                return remove

            rows.append(card(
                ft.Row([
                    ft.Text(item.get("image", "📦"), size=32),
                    gap(w=12),
                    ft.Column([
                        ft.Text(item["name"], weight=ft.FontWeight.W_600,
                                size=15, color=TEXT_DARK),
                        caption(f"{item['price']:.2f} ₴ / {item.get('unit','шт')}"),
                    ], expand=True),
                    ft.Row([
                        ft.Text("Кіл:", color=TEXT_MUTED, size=13),
                        qty_field,
                        secondary_btn("✓", on_click=make_update(item, qty_field)),
                    ]),
                    gap(w=12),
                    ft.Text(f"{item['qty'] * item['price']:.2f} ₴",
                            weight=ft.FontWeight.BOLD, size=16, color=PRIMARY),
                    gap(w=8),
                    ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_color=DANGER,
                                  on_click=make_remove(item["product_id"])),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=14,
            ))

        total = state.cart_total()

        def checkout(_):
            order, err = create_order(
                state.current_user["id"],
                state.current_user["name"],
                state.cart,
            )
            if err:
                snack(page, err, error=True)
                return
            state.clear_cart()
            snack(page, f"✅ Замовлення #{order['id'][:8]} оформлено!")
            refresh()

        summary = card(
            ft.Column([
                h2("Підсумок"),
                ft.Divider(thickness=0.5, color=BORDER),
                *[ft.Row([
                    ft.Text(i["name"], color=TEXT_DARK, size=13, expand=True),
                    ft.Text(f"{i['qty']} × {i['price']:.0f} = {i['qty']*i['price']:.2f} ₴",
                            color=TEXT_MUTED, size=13),
                ]) for i in state.cart],
                ft.Divider(thickness=0.5, color=BORDER),
                ft.Row([
                    ft.Text("РАЗОМ:", weight=ft.FontWeight.BOLD, size=18, color=TEXT_DARK),
                    ft.Text(f"{total:.2f} ₴", weight=ft.FontWeight.BOLD,
                            size=22, color=ACCENT),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                gap(h=8),
                primary_btn("🛒 Оформити замовлення", on_click=checkout, width=320),
            ]),
            padding=20, bgcolor="#FFF8F0",
        )

        return ft.Column(
            [ft.Column(rows, spacing=8), gap(h=8), summary],
            spacing=0, scroll="auto",
        )

    # ── Orders ────────────────────────────────────────────────────────────────

    def build_orders():
        orders = get_user_orders(state.current_user["id"])
        if not orders:
            return ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.RECEIPT_LONG, size=64, color=TEXT_MUTED),
                    ft.Text("Замовлень ще немає", size=18, color=TEXT_MUTED),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                alignment=ft.Alignment(0, 0), expand=True,
            )
        rows = []
        for o in reversed(orders):
            def make_return(order):
                def do_return(_):
                    ok, err = process_return(order["id"], "Повернення клієнтом")
                    snack(page, err if err else "Повернення оформлено", error=bool(err))
                    if not err: refresh()
                return do_return

            items_text = ", ".join(f"{i['name']} ×{i['qty']}" for i in o["items"])
            sc = status_color(o["status"])
            rows.append(card(
                ft.Column([
                    ft.Row([
                        ft.Text(f"#{o['id'][:8]}", weight=ft.FontWeight.W_600,
                                size=15, color=TEXT_DARK),
                        badge(o["status"], color=sc),
                        ft.Text(o["created_at"][:10], color=TEXT_MUTED, size=12),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    caption(items_text),
                    ft.Row([
                        ft.Text(f"Сума: {o['total']:.2f} ₴",
                                weight=ft.FontWeight.BOLD, color=PRIMARY, size=15),
                        danger_btn("Повернути", on_click=make_return(o),
                                   icon=ft.Icons.UNDO)
                        if o["status"] not in ("Повернено", "Скасовано")
                        else ft.Container(),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ], spacing=6),
                padding=16,
            ))
        return ft.Column(rows, spacing=8, scroll="auto")

    # ── Profile ───────────────────────────────────────────────────────────────

    def build_profile():
        u = state.current_user
        return card(
            ft.Column([
                ft.Row([
                    ft.CircleAvatar(
                        content=ft.Text(u["name"][0].upper(), size=28, color="white"),
                        bgcolor=ACCENT, radius=36,
                    ),
                    gap(w=16),
                    ft.Column([h2(u["name"]), caption(u["email"]),
                               caption(u.get("phone", ""))]),
                ]),
                ft.Divider(thickness=0.5, color=BORDER),
                ft.ListTile(
                    leading=ft.Icon(ft.Icons.SHOPPING_BAG, color=ACCENT),
                    title=ft.Text("Всього замовлень"),
                    trailing=ft.Text(str(len(get_user_orders(u["id"]))),
                                     weight=ft.FontWeight.BOLD, color=PRIMARY, size=18),
                ),
                ft.ListTile(
                    leading=ft.Icon(ft.Icons.ACCOUNT_CIRCLE, color=ACCENT),
                    title=ft.Text("Роль"),
                    trailing=badge("Клієнт", color=PRIMARY),
                ),
            ]),
            padding=24,
        )

    # ── Tabs — новий API flet 0.85 ────────────────────────────────────────────
    # ft.Tabs(length=N, content=Column([TabBar, TabBarView]))
    # on_change — на ft.Tabs

    builders = [build_cart, build_orders, build_profile]

    def render(idx):
        tab_content.controls.clear()
        tab_content.controls.append(builders[idx]())
        page.update()

    cart_count = sum(i["qty"] for i in state.cart)

    tab_bar = ft.TabBar(
        tabs=[
            ft.Tab(label=f"🛒 Кошик ({cart_count})", icon=ft.Icons.SHOPPING_CART),
            ft.Tab(label="📦 Замовлення", icon=ft.Icons.RECEIPT_LONG),
            ft.Tab(label="👤 Профіль", icon=ft.Icons.PERSON),
        ],
        indicator_color=ACCENT,
        label_color=PRIMARY,
    )

    tab_bar_view = ft.TabBarView(
        expand=True,
        # Вміст керується вручну через tab_content для динамічного оновлення
        controls=[tab_content],
    )

    tabs = ft.Tabs(
        length=3,
        expand=True,
        on_change=lambda e: render(e.control.selected_index),
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[tab_bar, tab_bar_view],
        ),
    )

    def refresh():
        # Оновити лейбл першої вкладки
        count = sum(i["qty"] for i in state.cart)
        tab_bar.tabs[0].label = f"🛒 Кошик ({count})"
        render(tabs.selected_index)

    render(0)

    return ft.View(
        route = "/client",
        bgcolor=LIGHT_BG,
        padding=0,
        controls=[
            ft.Column(
                [
                    top_nav(page, state, on_nav),
                    ft.Container(
                        content=ft.Column([
                            h1("Кабінет клієнта"),
                            gap(h=4),
                            tabs,
                        ], expand=True, spacing=8),
                        padding=24,
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            )
        ],
        scroll="auto",
    )
