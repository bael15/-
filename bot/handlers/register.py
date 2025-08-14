from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton, Contact
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from asgiref.sync import sync_to_async

from bot.models import TelegramUser
from bot.keyboards.reply import get_main_menu

router = Router()

class RegisterState(StatesGroup):
    full_name = State()
    phone = State()
    address = State()

@sync_to_async
def get_user(telegram_id: int):
    return TelegramUser.objects.filter(telegram_id=telegram_id).first()

@sync_to_async
def create_user(telegram_id: int, full_name: str, phone: str, address: str):
    first_name = full_name.split()[0]
    last_name = " ".join(full_name.split()[1:]) if len(full_name.split()) > 1 else ""

    user, created = TelegramUser.objects.get_or_create(
        telegram_id=telegram_id,
        defaults={
            "first_name": first_name,
            "last_name": last_name,
            "phone": phone,
            "address": address
        }
    )
    if not created:
        user.first_name = first_name
        user.last_name = last_name
        user.phone = phone
        user.address = address
        user.save()

@router.message(F.text.lower() == "/start")
async def cmd_start(message: Message):
    user = await get_user(message.from_user.id)
    if user:
        await message.answer("Вы уже зарегистрированы. Используйте меню:", reply_markup=get_main_menu())
    else:
        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="Регистрация")]],
            resize_keyboard=True
        )
        await message.answer("Добро пожаловать! Пройдите регистрацию:", reply_markup=kb)

@router.message(F.text.lower() == "регистрация")
async def start_registration(message: Message, state: FSMContext):
    await message.answer("Введите ваше имя и фамилию:")
    await state.set_state(RegisterState.full_name)

@router.message(RegisterState.full_name)
async def register_full_name(message: Message, state: FSMContext):
    await state.update_data(full_name=message.text.strip())
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Отправить номер", request_contact=True)]],
        resize_keyboard=True
    )
    await message.answer("Отправьте свой номер телефона:", reply_markup=kb)
    await state.set_state(RegisterState.phone)

@router.message(RegisterState.phone)
async def register_phone(message: Message, state: FSMContext):
    if message.contact and isinstance(message.contact, Contact):
        phone = message.contact.phone_number
    else:
        phone = message.text.strip()
    if len(phone) < 7:
        await message.answer("Введите корректный номер.")
        return
    await state.update_data(phone=phone)
    await message.answer("Введите адрес доставки:", reply_markup=ReplyKeyboardRemove())
    await state.set_state(RegisterState.address)

@router.message(RegisterState.address)
async def register_address(message: Message, state: FSMContext):
    address = message.text.strip()
    if len(address) < 5:
        await message.answer("Введите корректный адрес.")
        return
    await state.update_data(address=address)
    data = await state.get_data()

    try:
        await create_user(
            telegram_id=message.from_user.id,
            full_name=data["full_name"],
            phone=data["phone"],
            address=data["address"]
        )
    except Exception as e:
        await message.answer(f"Ошибка сохранения: {e}")
        return

    await message.answer(
        f"✅ Регистрация завершена!\n"
        f"👤 Имя: {data['full_name']}\n"
        f"📱 Телефон: {data['phone']}\n"
        f"🏡 Адрес: {data['address']}",
        reply_markup=get_main_menu()
    )
    await state.clear()

