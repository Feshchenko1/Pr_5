from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👔 Каталог"), KeyboardButton(text="💰 Баланс")],
            [KeyboardButton(text="ℹ️ Інфо"), KeyboardButton(text="🌤 Погода для аутфіту")]
        ],
        resize_keyboard=True,
        input_field_placeholder="Оберіть пункт меню..."
    )
def catalog_keyboard(categories):
    buttons = []
    for cat in categories:
        buttons.append([InlineKeyboardButton(text=cat.name, callback_data=f"category_{cat.id}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
