import flet as ft
from buildmart.models import search_products, CATEGORIES
from .theme import (
    card, primary_btn, secondary_btn, top_nav, snack,
    ACCENT, PRIMARY, TEXT_DARK, TEXT_MUTED, BORDER, LIGHT_BG, CARD_BG,
    ALIGN_CENTER, gap,
)


def catalog_view(page: ft.Page, state, on_nav) -> ft.View:
    search_field = ft.TextField(
        hint_text="Пошук товарів...",
        prefix_icon=ft.Icons.SEARCH,
        border_color=BORDER,
        focused_border_color=ACCENT,
        border_radius=10,
        expand=True,
        on_submit=lambda _: apply_filter(),
    )

    cat_dropdown = ft.Dropdown(
        label="Категорія",
        width=200,
        border_color=BORDER,
        focused_border_color=ACCENT,
        border_radius=8,
        options=[ft.dropdown.Option("", "Всі категорії")] +
                [ft.dropdown.Option(c, c) for c in CATEGORIES],
        value="",
    )

    in_stock_cb = ft.Checkbox(label="Тільки в наявності", value=False)

    products_grid = ft.GridView(
        expand=True,
        runs_count=4,
        max_extent=260,
        child_aspect_ratio=0.72,
        spacing=16,
        run_spacing=16,
        padding=ft.Padding.all(4),
    )

    no_results = ft.Container(
        content=ft.Column([
            ft.Icon(ft.Icons.SEARCH_OFF, size=64, color=TEXT_MUTED),
            ft.Text("Нічого не знайдено", size=18, color=TEXT_MUTED),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        alignment=ALIGN_CENTER,
        expand=True,
        visible=False,
    )

    def product_card(p: dict) -> ft.Container:
        in_stock = p["stock"] > 0
        stock_color = "#2E7D32" if in_stock else "#C62828"
        stock_text = (f"В наявності: {p['stock']} {p.get('unit','шт')}"
                      if in_stock else "Немає в наявності")

        def add_to_cart(_):
            if not state.is_client:
                snack(page, "Увійдіть як клієнт, щоб додати в кошик", error=True)
                return
            if not in_stock:
                snack(page, "Товар відсутній на складі", error=True)
                return
            state.add_to_cart(p, 1)
            snack(page, f"✅ {p['name']} додано в кошик!")
            on_nav("/catalog")
        if in_stock:
            btn = primary_btn("В кошик", on_click=add_to_cart,
                              icon=ft.Icons.ADD_SHOPPING_CART)
        else:
            btn = ft.OutlinedButton(
                content="Немає в наявності",
                disabled=True,
                style=ft.ButtonStyle(
                    color={"": TEXT_MUTED},
                    side={"": ft.BorderSide(1, BORDER)},
                    shape=ft.RoundedRectangleBorder(radius=8),
                ),
            )

        return ft.Container(
            content=ft.Column(
                [
                    ft.Container(
                        content=ft.Image(
                            src=p.get("image_path", ""),
                            height=80,
                            fit="cover",
                            expand=True,
                        ) if p.get("image_path") else ft.Text(p.get("image", "📦"), size=48),
                        alignment=ALIGN_CENTER,
                        height=80,
                        bgcolor=LIGHT_BG,
                        border_radius=ft.BorderRadius(12, 12, 0, 0),
                        clip_behavior="antiAlias",
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(p["category"], size=11, color=ACCENT,
                                        weight=ft.FontWeight.W_600),
                                ft.Text(p["name"], size=14,
                                        weight=ft.FontWeight.W_600,
                                        color=TEXT_DARK, max_lines=2,
                                        overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(p.get("description", ""), size=11,
                                        color=TEXT_MUTED, max_lines=2,
                                        overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Divider(thickness=0.5, color=BORDER),
                                ft.Row([
                                    ft.Text(f"{p['price']:.2f} ₴", size=18,
                                            weight=ft.FontWeight.BOLD, color=PRIMARY),
                                    ft.Text(f"/{p.get('unit','шт')}",
                                            size=12, color=TEXT_MUTED),
                                ]),
                                ft.Text(stock_text, size=11, color=stock_color),
                                gap(h=4),
                                btn,
                            ],
                            spacing=4,
                        ),
                        padding=ft.Padding.all(12),
                    ),
                ],
                spacing=0,
            ),
            bgcolor=CARD_BG,
            border_radius=12,
            border=ft.Border(top=ft.BorderSide(1, BORDER), right=ft.BorderSide(1, BORDER), bottom=ft.BorderSide(1, BORDER), left=ft.BorderSide(1, BORDER)),
            clip_behavior="hardEdge",
            shadow=ft.BoxShadow(
                blur_radius=8,
                color=ft.Colors.with_opacity(0.06, "black"),
                offset=ft.Offset(0, 3),
            ),
        )

    def apply_filter():
        query = search_field.value or ""
        cat = cat_dropdown.value or ""
        in_stock = in_stock_cb.value
        found = search_products(query=query, category=cat, in_stock_only=in_stock)

        products_grid.controls.clear()
        for p in found:
            products_grid.controls.append(product_card(p))

        no_results.visible = len(found) == 0
        products_grid.visible = len(found) > 0
        page.update()

    apply_filter()

    filter_bar = card(
        ft.Row([
            search_field,
            gap(w=12),
            cat_dropdown,
            gap(w=12),
            in_stock_cb,
            gap(w=12),
            secondary_btn("Знайти", on_click=lambda _: apply_filter(),
                          icon=ft.Icons.FILTER_LIST),
        ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
        padding=12,
    )

    hero = ft.Container(
        content=ft.Column(
            [
                ft.Text("🏗️ Будівельні матеріали", size=32,
                        weight=ft.FontWeight.BOLD, color="white"),
                ft.Text("Широкий асортимент для будь-якого проєкту",
                        size=16, color=ft.Colors.with_opacity(0.85, "white")),
            ],
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=PRIMARY,
        padding=ft.Padding.symmetric(horizontal=24, vertical=32),
        alignment=ALIGN_CENTER,
        gradient=ft.LinearGradient(
            colors=[PRIMARY, "#0D2B45"],
            begin=ft.Alignment(-1, -1),
            end=ft.Alignment(1, 1),
        ),
    )

    return ft.View(
        route = "/catalog",
        bgcolor=LIGHT_BG,
        padding=0,
        controls=[
            ft.Column(
                [
                    top_nav(page, state, on_nav),
                    hero,
                    ft.Container(
                        content=ft.Column(
                            [
                                filter_bar,
                                gap(h=8),
                                ft.Stack([products_grid, no_results], expand=True),
                            ],
                            expand=True,
                            spacing=0,
                        ),
                        padding=ft.Padding.all(20),
                        expand=True,
                    ),
                ],
                spacing=0,
                expand=True,
            )
        ],
        scroll="auto",
    )