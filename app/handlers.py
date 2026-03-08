import aiohttp
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, LabeledPrice, PreCheckoutQuery
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from sqlalchemy import select
from app.keyboards import main_menu, catalog_keyboard
from app.database.models import async_session, User, Category, Item
from config import WEATHER_API_KEY, PAYMENT_TOKEN
router = Router()

class RegState(StatesGroup):
    name = State()
    phone = State()
@router.message(CommandStart())

async def cmd_start(message: Message):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == message.from_user.id))
        if not user:
            session.add(User(tg_id=message.from_user.id))
            await session.commit()
    await message.answer(
        "👔 Вітаємо в магазині персонального ділового одягу!\nОберіть дію з меню нижче:",
        reply_markup=main_menu()
    )
@router.message(Command("help"))

async def cmd_help(message: Message):
    help_text = (
        "Доступні команди:\n"
        "/start - Головне меню\n"
        "/register - Реєстрація в системі\n"
        "/balance - Перевірити баланс\n"
        "/topup - Поповнити рахунок"
    )
    await message.answer(help_text)
@router.message(Command("info"))

@router.message(F.text == "ℹ️ Інфо")
async def info_handler(message: Message):
    await message.answer("Цей бот допоможе вам підібрати ідеальний діловий одяг: костюми, сорочки та краватки.")
@router.message(Command("register"))

async def cmd_register(message: Message, state: FSMContext):
    await message.answer("Будь ласка, введіть ваше ім'я:")
    await state.set_state(RegState.name)
@router.message(RegState.name)

async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Чудово! Тепер введіть ваш номер телефону:")
    await state.set_state(RegState.phone)
@router.message(RegState.phone)

async def process_phone(message: Message, state: FSMContext):
    data = await state.get_data()
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == message.from_user.id))
        if user:
            user.name = data['name']
            user.phone = message.text
            await session.commit()
    await state.clear()
    await message.answer("✅ Реєстрацію успішно завершено!", reply_markup=main_menu())
@router.message(Command("balance"))

@router.message(F.text == "💰 Баланс")

async def cmd_balance(message: Message):
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == message.from_user.id))
        balance = user.balance if user else 0.0
    await message.answer(f"💳 Ваш поточний баланс: <b>{balance:.2f} грн.</b>", parse_mode="HTML")
@router.message(Command("topup"))

async def cmd_topup(message: Message):
    if PAYMENT_TOKEN == "PAYMENT_TOKEN":
         await message.answer("⚠️ Функція оплати не налаштована. Додайте PAYMENT_TOKEN.")
         return
    prices = [LabeledPrice(label="Поповнення балансу", amount=10000)]
    await message.bot.send_invoice(
        chat_id=message.chat.id,
        title="Поповнення рахунку",
        description="Поповнення балансу вашого персонального кабінету на 100 грн",
        payload="topup_100",
        provider_token=PAYMENT_TOKEN,
        currency="UAH",
        prices=prices,
        start_parameter="test_topup_bot"
    )
@router.pre_checkout_query()

async def pre_checkout_handler(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)
@router.message(F.successful_payment)

async def successful_payment_handler(message: Message):
    amount = message.successful_payment.total_amount / 100
    async with async_session() as session:
        user = await session.scalar(select(User).where(User.tg_id == message.from_user.id))
        if user:
            user.balance += amount
            await session.commit()
    await message.answer(f"🎉 Оплату успішно проведено! Ваш баланс поповнено на {amount} грн.")
@router.message(F.text == "👔 Каталог")

async def catalog_handler(message: Message):
    async with async_session() as session:
        categories = (await session.scalars(select(Category))).all()
        if not categories:
            c1, c2, c3 = Category(name="Костюми"), Category(name="Сорочки"), Category(name="Краватки")
            session.add_all([c1, c2, c3])
            await session.commit()
            await session.refresh(c1)
            await session.refresh(c2)
            await session.refresh(c3)
            categories = [c1, c2, c3]
        items = (await session.scalars(select(Item))).all()
        if not items:
            cat_dict = {c.name: c.id for c in categories}
            test_items = [
                Item(name="Вовняний костюм 'Graphite'", price=15000, category_id=cat_dict.get("Костюми")),
                Item(name="Костюм-трійка 'Midnight Navy'", price=18500, category_id=cat_dict.get("Костюми")),
                Item(name="Літній костюм 'Light Grey'", price=12000, category_id=cat_dict.get("Костюми")),
                Item(name="Бавовняна сорочка Slim Fit 'White'", price=3200, category_id=cat_dict.get("Сорочки")),
                Item(name="Лляна сорочка 'Sky Blue'", price=2800, category_id=cat_dict.get("Сорочки")),
                Item(name="Сорочка Oxford 'Navy'", price=3500, category_id=cat_dict.get("Сорочки")),
                Item(name="Шовкова краватка 'Burgundy'", price=1500, category_id=cat_dict.get("Краватки")),
                Item(name="Краватка з візерунком 'Gold'", price=1800, category_id=cat_dict.get("Краватки")),
                Item(name="Класична краватка 'Deep Black'", price=1200, category_id=cat_dict.get("Краватки"))
            ]
            session.add_all(test_items)
            await session.commit()
    await message.answer("Оберіть категорію одягу:", reply_markup=catalog_keyboard(categories))
@router.message(F.text == "🌤 Погода для аутфіту")
async def weather_outfit_handler(message: Message):
    if WEATHER_API_KEY == "WEATHER_API_KEY":
        await message.answer("⚠️ API ключ для погоди не налаштований.")
        return
    city = "Kyiv"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ua"
    async with aiohttp.ClientSession() as http_session:
        async with http_session.get(url) as resp:
            if resp.status == 200:
                data = await resp.json()
                temp = data['main']['temp']
                desc = data['weather'][0]['description']
                if temp < 10:
                    rec = "Сьогодні доволі холодно. Радимо обрати вовняний костюм та класичне пальто."
                elif temp < 20:
                    rec = "Погода комфортна. Чудово підійде класична бавовняна сорочка та піджак."
                else:
                    rec = "Сьогодні тепло! Рекомендуємо легкий костюм з льону або сорочку без піджака."
                await message.answer(
                    f"🌤 Погода у {city}: {temp}°C, {desc}.\n\n📌 <b>Рекомендація:</b> {rec}",
                    parse_mode="HTML"
                )
            else:
                await message.answer("❌ На жаль, не вдалося отримати дані про погоду. Перевірте API ключ.")
@router.callback_query(F.data.startswith("category_"))

async def category_callback_handler(callback: CallbackQuery):
    cat_id = int(callback.data.split("_")[1])
    async with async_session() as session:
        category = await session.get(Category, cat_id)
        if category:
            items = (await session.scalars(select(Item).where(Item.category_id == cat_id))).all()
            if items:
                response = f"👗 <b>{category.name}</b> в наявності:\n\n"
                for item in items:
                    response += f"▫️ {item.name} — <b>{item.price:.0f} ₴</b>\n"
                await callback.message.answer(response, parse_mode="HTML")
            else:
                await callback.message.answer(f"👗 Ви обрали: <b>{category.name}</b>.\n(Товари тимчасово відсутні)", parse_mode="HTML")
        else:
            await callback.message.answer("❌ Категорію не знайдено.")
    await callback.answer()
