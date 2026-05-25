import asyncio
import flet as ft
from models.state import AppState
from views import catalog_view, login_view, register_view, client_view, admin_view
from views.theme import theme, page_bg


def main(page: ft.Page):
    page.title = "BuildMart — Будівельні матеріали"
    page.theme = theme()
    page.bgcolor = page_bg()
    page.window.width = 1280
    page.window.height = 860
    page.window.min_width = 800
    page.window.min_height = 600
    page.padding = 0

    state = AppState()

    # FilePickers — створюються один раз, зберігаються між навігацією
    _pickers = {}

    def navigate(route: str):
        asyncio.create_task(page.push_route(route))

    def route_change(*args):
        route = page.route or "/"
        print(f"[Route] {route}")

        # Створюємо FilePickers один раз всередині callback (context.page доступний)
        if "add" not in _pickers:
            _pickers["add"] = ft.FilePicker()
            _pickers["edit"] = ft.FilePicker()
            page.update()  # Реєструємо сервіси у Flutter до першого використання

        page.views.clear()

        page.views.append(catalog_view(page, state, navigate))

        if route in ("/login",):
            page.views.append(login_view(page, state, navigate))

        elif route in ("/register",):
            page.views.append(register_view(page, state, navigate))

        elif route == "/client":
            if state.is_client:
                page.views.append(client_view(page, state, navigate))
            else:
                page.views.append(login_view(page, state, navigate))

        elif route == "/admin":
            if state.is_admin:
                page.views.append(admin_view(page, state, navigate, _pickers["add"], _pickers["edit"]))
            else:
                page.views.append(login_view(page, state, navigate))

        page.update()

    async def view_pop(e: ft.ViewPopEvent):
        if e.view is not None:
            page.views.remove(e.view)
            top_view = page.views[-1]
            await page.push_route(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop

    route_change()


if __name__ == "__main__":
    ft.run(main)