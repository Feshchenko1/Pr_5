import asyncio
from sqlalchemy import select
from app.database.models import async_session, Category, Item, init_db
async def seed_items():
    await init_db()
    async with async_session() as session:
        categories = (await session.scalars(select(Category))).all()
        if not categories:
            print("❌ Категорії не знайдені. Спершу натисніть 'Каталог' у боті.")
            return
        c_suits = next((c.id for c in categories if c.name == "Костюми"), 1)
        c_shirts = next((c.id for c in categories if c.name == "Сорочки"), 2)
        c_ties = next((c.id for c in categories if c.name == "Краватки"), 3)
        items = (await session.scalars(select(Item))).all()
        if not items:
            print("📦 Додаємо тестові товари...")
            test_items = [
                Item(name="Класичний синій костюм", price=5500.0, category_id=c_suits),
                Item(name="Вовняний костюм-трійка", price=8200.0, category_id=c_suits),
                Item(name="Двобортний сірий костюм", price=6500.0, category_id=c_suits),
                Item(name="Біла бавовняна сорочка", price=1200.0, category_id=c_shirts),
                Item(name="Блакитна сорочка slim-fit", price=1400.0, category_id=c_shirts),
                Item(name="Шовкова краватка (бордо)", price=600.0, category_id=c_ties),
                Item(name="Краватка з візерунком (графіт)", price=450.0, category_id=c_ties)
            ]
            session.add_all(test_items)
            await session.commit()
            print("✅ Товари успішно додано!")
        else:
            print("ℹ️ Товари вже існують в базі даних.")
if __name__ == "__main__":
    asyncio.run(seed_items())
