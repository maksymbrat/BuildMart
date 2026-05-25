import flet as ft
from buildmart.models import (
    get_products, add_product, update_product, delete_product,
    get_orders, update_order_status, get_all_clients, delete_user,
    get_report, CATEGORIES, search_products,
)
from .theme import (
    card, primary_btn, secondary_btn, danger_btn, text_field,
    h1, h2, caption, top_nav, snack, confirm_dialog,
    ACCENT, PRIMARY, TEXT_DARK, TEXT_MUTED, BORDER,
    LIGHT_BG, SUCCESS, DANGER, status_color, badge, gap,
)


def admin_view(page: ft.Page, state, on_nav, _file_picker_add: ft.FilePicker = None, _file_picker_edit: ft.FilePicker = None) -> ft.View:
    if not state.is_admin:
        on_nav("/login")
        return ft.View(route="/admin", controls=[])

    # FilePickers передаються з main.py — вже зареєстровані у Flutter до цього моменту

    # ── Products ──────────────────────────────────────────────────────────────

    def build_products():
        search_tf = ft.TextField(
            hint_text="Пошук...", prefix_icon=ft.Icons.SEARCH,
            border_radius=8, border_color=BORDER,
            focused_border_color=ACCENT, expand=True,
        )
        products_list = ft.Column(spacing=8)



        def render_products(query=""):
            found = search_products(query=query)
            products_list.controls.clear()
            for p in found:
                def make_delete(pid, pname):
                    def do():
                        delete_product(pid)
                        snack(page, f"✅ '{pname}' видалено")
                        render_products(search_tf.value or "")
                        page.update()
                    return do

                def make_edit(product):
                    async def do_edit(_):
                        await show_edit_dialog(product)
                    return do_edit

                img_path = p.get("image_path", "")
                product_thumb = ft.Image(
                    src=img_path, width=44, height=44,
                    fit="cover", border_radius=6,
                ) if img_path else ft.Container(
                    content=ft.Text(p.get("image", "📦"), size=26),
                    width=44, height=44,
                    bgcolor="#F0F4F8", border_radius=6,
                    alignment=ft.Alignment(0, 0),
                )
                products_list.controls.append(card(
                    ft.Row([
                        product_thumb,
                        gap(w=10),
                        ft.Column([
                            ft.Text(p["name"], weight=ft.FontWeight.W_600,
                                    size=14, color=TEXT_DARK),
                            caption(f"{p['category']} · {p['price']:.2f} ₴/{p.get('unit','шт')}"),
                        ], expand=True),
                        badge(f"Склад: {p['stock']}",
                              color=SUCCESS if p['stock'] > 10 else DANGER),
                        gap(w=8),
                        secondary_btn("✏️", on_click=make_edit(p)),
                        gap(w=4),
                        ft.IconButton(
                            ft.Icons.DELETE_OUTLINE, icon_color=DANGER,
                            on_click=lambda _, pid=p["id"], pn=p["name"]:
                                confirm_dialog(page, "Видалити товар",
                                               f"Видалити '{pn}'?",
                                               make_delete(pid, pn)),
                        ),
                    ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    padding=12,
                ))
            page.update()

        async def show_add_dialog(_):
            nf = text_field("Назва товару")
            df = text_field("Опис")
            pf = text_field("Ціна (₴)")
            sf = text_field("Кількість на складі")
            uf = text_field("Одиниця (шт, кг, м² ...)")
            cat_dd = ft.Dropdown(
                label="Категорія", border_color=BORDER, border_radius=8,
                options=[ft.dropdown.Option(c, c) for c in CATEGORIES],
                fill_color="#FFFFFF", filled=True,
                label_style=ft.TextStyle(color="#3D5166", size=13),
                text_style=ft.TextStyle(color=TEXT_DARK, size=14),
            )
            err = ft.Text("", color=DANGER, size=12)

            selected_image_path = {"value": ""}
            img_preview = ft.Image(
                src="", width=120, height=90,
                fit="cover",
                border_radius=8,
                visible=False,
            )
            img_placeholder = ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.IMAGE_OUTLINED, size=32, color=TEXT_MUTED),
                    ft.Text("Фото не вибрано", size=11, color=TEXT_MUTED),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                width=120, height=90,
                bgcolor="#F0F4F8",
                border_radius=8,
                alignment=ft.Alignment(0, 0),
                border=ft.Border(top=ft.BorderSide(1.5, BORDER), right=ft.BorderSide(1.5, BORDER), bottom=ft.BorderSide(1.5, BORDER), left=ft.BorderSide(1.5, BORDER)),
            )
            img_filename = ft.Text("", size=11, color=TEXT_MUTED, italic=True)

            async def pick_image_add(_):
                files = await _file_picker_add.pick_files(
                    dialog_title="Виберіть фото товару",
                    file_type=ft.FilePickerFileType.CUSTOM,
                    allowed_extensions=["jpg", "jpeg", "png", "webp", "gif"],
                    allow_multiple=False,
                )
                if files:
                    f = files[0]
                    selected_image_path["value"] = f.path or ""
                    img_preview.src = f.path or ""
                    img_preview.visible = True
                    img_placeholder.visible = False
                    img_filename.value = f.name
                else:
                    selected_image_path["value"] = ""
                    img_preview.visible = False
                    img_placeholder.visible = True
                    img_filename.value = ""
                page.update()

            photo_row = ft.Row([
                ft.Stack([img_placeholder, img_preview]),
                gap(w=12),
                ft.Column([
                    ft.Text("Фото товару", size=13, color="#3D5166",
                            weight=ft.FontWeight.W_500),
                    secondary_btn("📁 Вибрати фото", on_click=pick_image_add),
                    img_filename,
                ], spacing=6),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER)

            dlg = ft.AlertDialog(
                title=ft.Text("➕ Новий товар", weight=ft.FontWeight.BOLD),
                content=ft.Column(
                    [nf, df, cat_dd, pf, sf, uf, photo_row, err],
                    width=420, spacing=10, scroll="auto",
                ),
                actions_alignment=ft.MainAxisAlignment.END,
            )

            def save(_):
                product, error = add_product(
                    nf.value, cat_dd.value, pf.value,
                    sf.value, uf.value or "шт", df.value,
                    image_path=selected_image_path["value"],
                )
                if error:
                    err.value = error
                    page.update()
                    return
                page.pop_dialog()
                snack(page, f"✅ Товар '{product['name']}' додано")
                render_products()

            def cancel(_):
                page.pop_dialog()

            dlg.actions = [
                ft.TextButton(content=ft.Text("Скасувати"), on_click=cancel),
                primary_btn("Додати", on_click=save),
            ]
            page.show_dialog(dlg)

        async def show_edit_dialog(product):
            import os
            nf = text_field("Назва", value=product["name"])
            df = text_field("Опис", value=product.get("description", ""))
            pf = text_field("Ціна (₴)", value=str(product["price"]))
            sf = text_field("Склад", value=str(product["stock"]))
            uf = text_field("Одиниця", value=product.get("unit", "шт"))
            err = ft.Text("", color=DANGER, size=12)

            existing_path = product.get("image_path", "")
            selected_image_path = {"value": existing_path}
            has_existing = bool(existing_path)

            img_preview = ft.Image(
                src=existing_path if has_existing else "",
                width=120, height=90,
                fit="cover",
                border_radius=8,
                visible=has_existing,
            )
            img_placeholder = ft.Container(
                content=ft.Column([
                    ft.Icon(ft.Icons.IMAGE_OUTLINED, size=32, color=TEXT_MUTED),
                    ft.Text("Фото не вибрано", size=11, color=TEXT_MUTED),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4),
                width=120, height=90,
                bgcolor="#F0F4F8",
                border_radius=8,
                alignment=ft.Alignment(0, 0),
                border=ft.Border(top=ft.BorderSide(1.5, BORDER), right=ft.BorderSide(1.5, BORDER), bottom=ft.BorderSide(1.5, BORDER), left=ft.BorderSide(1.5, BORDER)),
                visible=not has_existing,
            )
            img_filename = ft.Text(
                os.path.basename(existing_path) if has_existing else "",
                size=11, color=TEXT_MUTED, italic=True,
            )

            async def pick_image_edit(_):
                files = await _file_picker_edit.pick_files(
                    dialog_title="Виберіть фото товару",
                    file_type=ft.FilePickerFileType.CUSTOM,
                    allowed_extensions=["jpg", "jpeg", "png", "webp", "gif"],
                    allow_multiple=False,
                )
                if files:
                    f = files[0]
                    selected_image_path["value"] = f.path or ""
                    img_preview.src = f.path or ""
                    img_preview.visible = True
                    img_placeholder.visible = False
                    img_filename.value = f.name
                else:
                    selected_image_path["value"] = existing_path
                    img_preview.src = existing_path if existing_path else ""
                    img_preview.visible = bool(existing_path)
                    img_placeholder.visible = not bool(existing_path)
                    img_filename.value = os.path.basename(existing_path) if existing_path else ""
                page.update()

            photo_row = ft.Row([
                ft.Stack([img_placeholder, img_preview]),
                gap(w=12),
                ft.Column([
                    ft.Text("Фото товару", size=13, color="#3D5166",
                            weight=ft.FontWeight.W_500),
                    secondary_btn("📁 Вибрати фото", on_click=pick_image_edit),
                    img_filename,
                ], spacing=6),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER)

            dlg = ft.AlertDialog(
                title=ft.Text(f"✏️ {product['name']}", weight=ft.FontWeight.BOLD),
                content=ft.Column(
                    [nf, df, pf, sf, uf, photo_row, err],
                    width=420, spacing=10, scroll="auto",
                ),
                actions_alignment=ft.MainAxisAlignment.END,
            )

            def save(_):
                ok, error = update_product(
                    product["id"],
                    name=nf.value, description=df.value,
                    price=pf.value, stock=sf.value, unit=uf.value,
                    image_path=selected_image_path["value"],
                )
                if error:
                    err.value = error
                    page.update()
                    return
                page.pop_dialog()
                snack(page, "✅ Товар оновлено")
                render_products()

            def cancel(_):
                page.pop_dialog()

            dlg.actions = [
                ft.TextButton(content=ft.Text("Скасувати"), on_click=cancel),
                primary_btn("Зберегти", on_click=save),
            ]
            page.show_dialog(dlg)

        render_products()

        return ft.Column([
            ft.Row([
                h2("📦 Управління товарами"),
                primary_btn(" Додати товар", on_click=show_add_dialog, icon=ft.Icons.ADD),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            ft.Row([
                search_tf,
                secondary_btn("Шукати",
                              on_click=lambda _: render_products(search_tf.value),
                              icon=ft.Icons.SEARCH),
            ]),
            gap(h=4),
            products_list,
        ], spacing=12, scroll="auto", expand=True)

    # ── Orders ────────────────────────────────────────────────────────────────

    def build_orders():
        orders = get_orders()
        statuses = ["Новий", "В обробці", "Доставляється", "Виконано", "Скасовано"]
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
            def make_status_change(oid):
                def on_select(e):
                    update_order_status(oid, e.control.value)
                    snack(page, "Статус оновлено")
                return on_select

            items_text = ", ".join(f"{i['name']} ×{i['qty']}" for i in o["items"])
            rows.append(card(
                ft.Column([
                    ft.Row([
                        ft.Text(f"#{o['id'][:8]}", weight=ft.FontWeight.BOLD, color=TEXT_DARK),
                        ft.Text(o["user_name"], color=TEXT_MUTED, size=13),
                        ft.Text(o["created_at"][:10], color=TEXT_MUTED, size=12),
                        ft.Text(f"{o['total']:.2f} ₴", weight=ft.FontWeight.BOLD,
                                color=PRIMARY, size=16),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                    caption(items_text),
                    ft.Row([
                        ft.Text("Статус:", color=TEXT_MUTED, size=13),
                        ft.Dropdown(
                            value=o["status"],
                            options=[ft.dropdown.Option(s, s) for s in statuses],
                            width=200, border_radius=8, border_color=BORDER,
                            on_select=make_status_change(o["id"]),
                        ),
                    ]),
                ], spacing=6),
                padding=14,
            ))
        return ft.Column(
            [h2("🧾 Замовлення"), ft.Column(rows, spacing=8)],
            spacing=12, scroll="auto", expand=True,
        )

    # ── Clients ───────────────────────────────────────────────────────────────

    def build_clients():
        clients = get_all_clients()
        if not clients:
            return ft.Container(
                content=ft.Text("Клієнтів ще немає", size=18, color=TEXT_MUTED),
                alignment=ft.Alignment(0, 0), expand=True,
            )
        rows = []
        for u in clients:
            def make_delete(uid, uname):
                def do():
                    delete_user(uid)
                    snack(page, f"Користувача '{uname}' видалено")
                    page.go("/admin")
                return do

            orders_count = len([o for o in get_orders() if o["user_id"] == u["id"]])
            rows.append(card(
                ft.Row([
                    ft.CircleAvatar(
                        content=ft.Text(u["name"][0].upper(), color="white"),
                        bgcolor=ACCENT, radius=20,
                    ),
                    gap(w=12),
                    ft.Column([
                        ft.Text(u["name"], weight=ft.FontWeight.W_600, color=TEXT_DARK),
                        caption(f"{u['email']} · {u.get('phone', '')}"),
                    ], expand=True),
                    badge(f"{orders_count} замовлень", color=PRIMARY),
                    gap(w=8),
                    ft.IconButton(
                        ft.Icons.DELETE_OUTLINE, icon_color=DANGER,
                        on_click=lambda _, uid=u["id"], un=u["name"]:
                            confirm_dialog(page, "Видалити клієнта",
                                           f"Видалити '{un}'?", make_delete(uid, un)),
                    ),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=12,
            ))
        return ft.Column(
            [h2(f"👥 Клієнти ({len(clients)})"), ft.Column(rows, spacing=8)],
            spacing=12, scroll="auto", expand=True,
        )

    # ── Reports ───────────────────────────────────────────────────────────────

    def build_reports():
        r = get_report()

        def stat_card(emoji, value, label, color=PRIMARY):
            return card(ft.Column([
                ft.Text(emoji, size=32),
                ft.Text(str(value), size=22, weight=ft.FontWeight.BOLD, color=color),
                caption(label),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER), padding=20)

        stats = ft.Row([
            stat_card("💰", f"{r['total_revenue']:,.0f} ₴", "Загальний дохід"),
            stat_card("📦", r['total_orders'], "Замовлень"),
            stat_card("↩️", r['total_returns'], "Повернень", DANGER),
            stat_card("👥", r['total_clients'], "Клієнтів", SUCCESS),
        ], spacing=16, wrap=True)

        low_items = [
            ft.ListTile(
                leading=ft.Icon(ft.Icons.WARNING, color=DANGER),
                title=ft.Text(p["name"]),
                trailing=ft.Text(f"Залишок: {p['stock']}", color=DANGER,
                                 weight=ft.FontWeight.BOLD),
            ) for p in r["low_stock"]
        ] or [caption("Всі товари в наявності ✅")]

        top_items = [
            ft.ListTile(
                leading=ft.Text(f"{i+1}.", weight=ft.FontWeight.BOLD,
                                color=ACCENT, size=16),
                title=ft.Text(p["name"]),
                trailing=ft.Text(f"{p['qty']} шт", color=PRIMARY,
                                 weight=ft.FontWeight.BOLD),
            ) for i, p in enumerate(r["top_products"])
        ] or [caption("Продажів ще немає")]

        return ft.Column([
            h2("📊 Звіти та аналітика"),
            stats,
            gap(h=8),
            ft.Row([
                ft.Container(
                    content=card(ft.Column([h2("⚠️ Малий залишок")] + low_items), padding=16),
                    expand=True,
                ),
                gap(w=16),
                ft.Container(
                    content=card(ft.Column([h2("🏆 Топ продажів")] + top_items), padding=16),
                    expand=True,
                ),
            ]),
        ], spacing=12, scroll="auto", expand=True)

    # ── Tabs (flet 0.85 API) ──────────────────────────────────────────────────

    tabs = ft.Tabs(
        length=4,
        expand=True,
        selected_index=0,
        content=ft.Column(
            expand=True,
            spacing=0,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="📦 Товари", icon=ft.Icons.INVENTORY_2),
                        ft.Tab(label="🧾 Замовлення", icon=ft.Icons.RECEIPT_LONG),
                        ft.Tab(label="👥 Клієнти", icon=ft.Icons.PEOPLE),
                        ft.Tab(label="📊 Звіти", icon=ft.Icons.BAR_CHART),
                    ],
                    indicator_color=ACCENT,
                    label_color=PRIMARY,
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[
                        ft.Container(content=build_products(), padding=ft.Padding(0, 16, 0, 0), expand=True),
                        ft.Container(content=build_orders(), padding=ft.Padding(0, 16, 0, 0), expand=True),
                        ft.Container(content=build_clients(), padding=ft.Padding(0, 16, 0, 0), expand=True),
                        ft.Container(content=build_reports(), padding=ft.Padding(0, 16, 0, 0), expand=True),
                    ],
                ),
            ],
        ),
    )

    return ft.View(
        route="/admin",
        bgcolor=LIGHT_BG,
        padding=0,
        controls=[
            ft.Column(
                [
                    top_nav(page, state, on_nav),
                    ft.Container(
                        content=ft.Column([
                            h1("🔧 Панель адміністратора"),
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