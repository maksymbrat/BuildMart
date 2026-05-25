import flet as ft
from buildmart.models import find_user, register_user
from .theme import (
    card, primary_btn, text_field, h1, top_nav, snack,
    ACCENT, TEXT_MUTED, BORDER, LIGHT_BG, DANGER, gap,
)


def login_view(page: ft.Page, state, on_nav) -> ft.View:
    email_field = text_field("Email", "admin@buildmart.ua")
    pass_field = text_field("Пароль", password=True)
    error_text = ft.Text("", color=DANGER, size=13)

    def do_login(_):
        email = email_field.value.strip()
        password = pass_field.value
        if not email or not password:
            error_text.value = "Заповніть усі поля"
            page.update()
            return
        user = find_user(email, password)
        if not user:
            error_text.value = "Невірний email або пароль"
            page.update()
            return
        state.current_user = user
        snack(page, f"Ласкаво просимо, {user['name']}! 👋")
        on_nav("/admin" if user["role"] == "admin" else "/client")

    form = card(
        ft.Column(
            [
                ft.Row([
                    ft.Icon(ft.Icons.LOCK_PERSON, color=ACCENT, size=32),
                    gap(w=10),
                    h1("Вхід до системи"),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Divider(thickness=0.5, color=BORDER),
                gap(h=8),
                email_field,
                gap(h=8),
                pass_field,
                gap(h=4),
                error_text,
                gap(h=12),
                primary_btn("Увійти", on_click=do_login,
                            icon=ft.Icons.LOGIN, width=360),
                gap(h=8),
                ft.Row(
                    [
                        ft.Text("Немає акаунту?", color=TEXT_MUTED, size=13),
                        ft.TextButton(
                            content="Зареєструватись",
                            on_click=lambda _: on_nav("/register"),
                            style=ft.ButtonStyle(color={"": ACCENT}),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                gap(h=4),
                ft.Container(
                    content=ft.Column([
                        ft.Text("💡 Тест-акаунт адміна:", size=13, color=TEXT_MUTED),
                        ft.Text("Email: admin@buildmart.ua   Пароль: admin123",
                                size=12, color=TEXT_MUTED),
                    ]),
                    bgcolor=LIGHT_BG, border_radius=8, padding=10,
                ),
            ],
            width=400,
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=32,
    )

    return ft.View(
        route = "/login",
        bgcolor=LIGHT_BG,
        padding=0,
        controls=[
            ft.Column(
                [
                    top_nav(page, state, on_nav),
                    ft.Container(
                        content=form,
                        expand=True,
                        alignment=ft.Alignment(0, 0),
                        padding=ft.Padding.all(40),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        ],
    )


def register_view(page: ft.Page, state, on_nav) -> ft.View:
    name_field = text_field("Ім'я та прізвище", "Іван Петренко")
    email_field = text_field("Email", "example@email.com")
    phone_field = text_field("Телефон", "+380501234567")
    pass_field = text_field("Пароль (мін. 6 символів)", password=True)
    pass2_field = text_field("Повторіть пароль", password=True)
    error_text = ft.Text("", color=DANGER, size=13)

    def do_register(_):
        name = name_field.value.strip()
        email = email_field.value.strip()
        phone = phone_field.value.strip()
        password = pass_field.value
        password2 = pass2_field.value
        if not all([name, email, phone, password, password2]):
            error_text.value = "Заповніть усі поля"
            page.update()
            return
        if password != password2:
            error_text.value = "Паролі не співпадають"
            page.update()
            return
        user, err = register_user(name, email, password, phone)
        if err:
            error_text.value = err
            page.update()
            return
        state.current_user = user
        snack(page, "✅ Реєстрація успішна! Ласкаво просимо!")
        on_nav("/client")

    form = card(
        ft.Column(
            [
                ft.Row([
                    ft.Icon(ft.Icons.PERSON_ADD, color=ACCENT, size=32),
                    gap(w=10),
                    h1("Реєстрація"),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Divider(thickness=0.5, color=BORDER),
                gap(h=8),
                name_field, gap(h=8),
                email_field, gap(h=8),
                phone_field, gap(h=8),
                pass_field, gap(h=8),
                pass2_field, gap(h=4),
                error_text, gap(h=12),
                primary_btn("Зареєструватись", on_click=do_register,
                            icon=ft.Icons.PERSON_ADD, width=360),
                gap(h=8),
                ft.Row(
                    [
                        ft.Text("Вже маєте акаунт?", color=TEXT_MUTED, size=13),
                        ft.TextButton(
                            content="Увійти",
                            on_click=lambda _: on_nav("/login"),
                            style=ft.ButtonStyle(color={"": ACCENT}),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            ],
            width=400,
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=32,
    )

    return ft.View(
        route = "/register",
        bgcolor=LIGHT_BG,
        padding=0,
        controls=[
            ft.Column(
                [
                    top_nav(page, state, on_nav),
                    ft.Container(
                        content=form,
                        expand=True,
                        alignment=ft.Alignment(0, 0),
                        padding=ft.Padding.all(40),
                    ),
                ],
                spacing=0,
                expand=True,
            )
        ],
    )
