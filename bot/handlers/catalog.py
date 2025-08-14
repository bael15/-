from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from asgiref.sync import sync_to_async

from bot.models import Product, CartItem, TelegramUser
from pathlib import Path
from bot.keyboards.reply import get_main_menu

router = Router()

# --- ORM wrappers ---
@sync_to_async
def get_all_products():
    return list(Product.objects.all())

@sync_to_async
def get_user(telegram_id: int):
    return TelegramUser.objects.filter(telegram_id=telegram_id).first()

@sync_to_async
def add_to_cart(user_id: int, product_id: int):
    item, created = CartItem.objects.get_or_create(user_id=user_id, product_id=product_id)
    if not created:
        item.quantity += 1
        item.save()
    return item

@sync_to_async
def remove_from_cart(user_id: int, product_id: int):
    try:
        item = CartItem.objects.get(user_id=user_id, product_id=product_id)
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
        else:
            item.delete()
        return True
    except CartItem.DoesNotExist:
        return False

@sync_to_async
def get_cart_items(user_id: int):
    return list(CartItem.objects.filter(user_id=user_id).select_related("product"))

@sync_to_async
def clear_cart(user_id: int):
    CartItem.objects.filter(user_id=user_id).delete()


@router.message(F.text.lower() == F.text == "🛍️ Каталог товаров")
async def show_catalog(message: Message):
    products = await get_all_products()

    if not products:
        return await message.answer("Каталог пуст.", reply_markup=get_main_menu())

    await message.answer("🛍️ Каталог товаров:", reply_markup=get_main_menu())

    for product in products:
        builder = InlineKeyboardBuilder()
        builder.button(text="➕ В корзину", callback_data=f"add:{product.id}")
        builder.button(text="➖ Удалить", callback_data=f"remove:{product.id}")
        builder.button(text="🛒 Посмотреть корзину", callback_data="view_cart")
        builder.adjust(1)

        text = (
            f"<b>{product.title}</b>\n\n"
            f"{product.description}\n\n"
            f"<b>Цена:</b> {product.price} сом"
        )
        
        try:
            image_path = Path("media/products") / product.image.name
            photo = FSInputFile(image_path)
            await message.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=builder.as_markup(),
                parse_mode="HTML"
            )
        except Exception as e:
            print(f"Ошибка при загрузке фото: {e}")
            await message.answer(
                f"{product.title}\n\n{product.description}\nЦена: {product.price} сом\n(Фото не загружено)",
                reply_markup=builder.as_markup()
            )

# --- Обработка кнопок добавления/удаления ---
@router.callback_query(F.data.startswith("add:"))
async def handle_add_to_cart(callback: CallbackQuery):
    product_id = int(callback.data.split(":")[1])
    user = await get_user(callback.from_user.id)
    if not user:
        return await callback.answer("Сначала зарегистрируйтесь через /start", show_alert=True)

    await add_to_cart(user.id, product_id)
    await callback.answer("Добавлено в корзину!")

@router.callback_query(F.data.startswith("remove:"))
async def handle_remove_from_cart(callback: CallbackQuery):
    product_id = int(callback.data.split(":")[1])
    user = await get_user(callback.from_user.id)
    if not user:
        return await callback.answer("Сначала зарегистрируйтесь через /start", show_alert=True)

    removed = await remove_from_cart(user.id, product_id)
    if removed:
        await callback.answer("Удалено из корзины!")
    else:
        await callback.answer("Товар не найден в корзине.")

# --- Просмотр корзины ---
@router.callback_query(F.data == "view_cart")
@router.message(F.text.lower() == F.text == "🛒 Корзина")
async def show_cart(callback_or_message):
    if isinstance(callback_or_message, CallbackQuery):
        user = await get_user(callback_or_message.from_user.id)
        send = callback_or_message.message.answer
    else:
        user = await get_user(callback_or_message.from_user.id)
        send = callback_or_message.answer

    if not user:
        return await send("Вы ещё не зарегистрированы. Напишите /start.")

    items = await get_cart_items(user.id)
    if not items:
        return await send("Ваша корзина пуста.")

    text = "🛒 <b>Ваша корзина:</b>\n\n"
    total = 0
    for item in items:
        subtotal = item.quantity * item.product.price
        total += subtotal
        text += f"📦 {item.product.title} — {item.quantity} × {item.product.price} = {subtotal} сом\n"

    text += f"\n<b>Итого:</b> {total} сом"

    kb = InlineKeyboardBuilder()
    kb.button(text="🧹 Очистить корзину", callback_data="clear_cart")
    kb.adjust(1)

    await send(text, parse_mode="HTML", reply_markup=kb.as_markup())

# --- Очистка корзины ---
@router.callback_query(F.data == "clear_cart")
async def handle_clear_cart(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    if not user:
        return await callback.answer("Вы не зарегистрированы", show_alert=True)

    await clear_cart(user.id)
    await callback.message.edit_text("🧹 Корзина успешно очищена.")
    await callback.answer("Корзина очищена")
