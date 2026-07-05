import email

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import( 
     Message,
     CallbackQuery,                    
     ReplyKeyboardMarkup, 
     KeyboardButton,
     InlineKeyboardMarkup,
     InlineKeyboardButton

     )

from forms.user import Form
from aiogram.fsm.context import FSMContext
from aiogram import Bot
from aiogram.types import FSInputFile
import aiosqlite
from aiogram import Bot
import asyncio 


router = Router()


subscribes = set()


async def notifier(bot: Bot):
    while True:
        if subscribes:
            for user_id in list(subscribes):
                try:
                    await bot.send_message(user_id, "Salom! Bu sizga yuborilgan xabar")
                except Exception as e:
                    print(f"Xatolik yuzaga keldi: {e}")

        await asyncio.sleep(10)  # 1 daqiqa kutish

# ----

DB_NAME = "itproger.sql"

async def init_db(id, full_name, age, email):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                email TEXT NOT NULL
            )
        """)
        await db.commit()


async def add_user():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO users (name, age, email) VALUES (?, ?, ?)", (name, age, email))
        await db.commit()

async def get_user():
    async with aiosqlite.connect(DB_NAME) as db:
       cursor = await db.execute("SELECT * FROM users WHERE id = ?", (user_id,))
       result = await cursor.fetchall()
       return result

# -----



# -----
import aiohttp

async def get_product(product_id):
    url = "https://fakestoreapi.com//products/3{prodcut_id}"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            if response.status == 200:
                data = await response.json()
                return data
            else:
                return None


# -----


@router.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await message.answer("siz bilan tanishishni boashlasak\nbirinchi bolip ismignizni kiritsangiz")
    await state.set_state(Form.name)


@router.message(Command("subscribe"))
async def subscribe(message: Message):
    user_id = message.from_user.id
    subscribes.add(user_id)
    await message.answer("Siz obuna bo'ldingiz! Sizga xabarlar yuboriladi.")

@router.message(Command("unsubscribe"))
async def unsubscribe(message: Message):
    user_id = message.from_user.id
    subscribes.discard(user_id)
    await message.answer("Siz obunadan chiqdingiz! Sizga xabarlar yuborilmaydi.")

@router.message(Command("reg"))
async def reg(message: Message):
    parts = message.text.strip().split()
    if len(parts) != 4 or not parts[2].isdigit() or "@" not in parts[3] or "." not in parts[3]:
        await message.answer("Iltimos, to'g'ri formatda ma'lumot kiriting: /reg <ism> <yosh> <email>")
        return

    await add_user(message.from_user.full_name, int(parts[2]), parts[3])


@router.message(Command("users"))
async def users(message: Message):
    users = await get_user()

    if not users:
        await message.answer("Hech qanday foydalanuvchi topilmadi")
    else:
        user_info = "\n".join([f"ID: {user[0]}, Ism: {user[1]}, Yosh: {user[2]}, Email: {user[3]}" for user in users])
        await message.answer(f"Foydalanuvchilar:\n{user_info}")

@router.message(Command("product"))
async def get_product_info(message: Message, state: FSMContext):
    product_id = message.text.split()[1] if len(message.text.split()) > 1 else None
    if not product_id:
        await message.answer("Iltimos, mahsulot ID sini kiriting")
        return

    product = await get_product(product_id)
    if product:
        await message.answer(f"Mahsulot: {product['title']}\nNarxi: ${product['price']}")
    else:
        await message.answer("Mahsulot topilmadi")

@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Sizning arizangiz bekor qilindi")



@router.message(Form.name, F.text)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("yoshizni kiriting")
    await state.set_state(Form.age)

@router.message(Form.age, F.text)
async def get_age(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("yoshizni raqam bilan kiriting")
        return
    if int (message.text) < 1 or int (message.text) > 100:
        await message.answer("yoshizni 1 dan 100 gacha kiriting")
        return

    await state.update_data(age=int(message.text))
    await message.answer("tabriklaymiz endi emailingizni kiriting")
    await state.set_state(Form.email)



@router.message(Form.email, F.text)
async def get_email(message: Message, state: FSMContext):
    email_text = message.text
    if "@" not in email_text or "." not in email_text:
        await message.answer("emailigniz hato yana urunip korin")
        return
    
    await state.update_data(email=email_text)

    data = await state.get_data()
    name = data["name"]
    age = data["age"]
    email = data["email"]

    await message.answer(f"tabriklaymiz {name}! Sizning ma'lumotlaringiz saqlandi.")
    await state.set_state(Form.email)
    await state.clear()


@router.message(F.photo)
async def handle_photo(message: Message):
    photo = message.photo[-1]
    file_id = photo.file_id

    await message.answer(
        f"Rasm qabul qilindi. File ID: <code>{file_id}</code>",
        parse_mode="HTML"
        ) 
    

    await message.answer_photo(
        photo=file_id,
        caption="Siz yuborgan rasm" )


@router.message(F.video)
async def handle_video(message: Message):
    video = message.video
    file_id = video.file_id
    duration = video.duration

    await message.answer(
        f"Video qabul qilindi. File ID: <code>{file_id}</code> <code>{duration}</code>",
        parse_mode="HTML"
        ) 
    

    await message.answer_video(
        video=file_id,
        caption="Siz yuborgan video" )
    

@router.message(F.animation)
async def handle_animation(message: Message):
    animation = message.animation
    

    await message.answer(
        f"Video qabul qilindi. File ID: <code>{animation.file_id}</code>",
        parse_mode="HTML"
        ) 
    

    await message.answer_animation(
        animation=animation.file_id,
        caption="Siz yuborgan animation" )

@router.message(F.document)
async def handle_document(message: Message, bot: Bot):
    document = message.document
    file_id = document.file_id

    file = await bot.get_file(file_id)
    file_path = file.file_path

    local_path = f"downloads/{document.file_name}"
    await bot.download_file(file_path=file_path, destination=local_path)

    await message.answer('fayl saqlandi!')

@router.message(Command("file"))
async def send_file(message: Message):
    file = FSInputFile("files/example.txt")

    await message.answer_document(file)