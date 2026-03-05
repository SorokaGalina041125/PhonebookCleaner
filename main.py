"""
PhonebookCleaner - очистка адресной книги
Учебный проект по обработке данных

Данные загружаются напрямую из репозитория Netology:
https://github.com/netology-code/py-homeworks-advanced/blob/master/5.Regexp/phonebook_raw.csv
"""

import csv
import re
import urllib.request
from io import StringIO

# ====================== НАСТРОЙКИ ======================
# URL с исходными данными (прямая ссылка на RAW файл)
DATA_URL = "https://raw.githubusercontent.com/netology-code/py-homeworks-advanced/master/5.Regexp/phonebook_raw.csv"

# Файл для сохранения результата
OUTPUT_FILE = "phonebook.csv"

# Индексы полей в списке контакта (для читаемости кода)
LASTNAME = 0   # фамилия
FIRSTNAME = 1  # имя
PATRONYMIC = 2 # отчество
ORGANIZATION = 3
POSITION = 4
PHONE = 5
EMAIL = 6

# ====================== ЗАГРУЗКА ДАННЫХ ======================
print("📂 Загружаем данные из:", DATA_URL)

try:
    # Загружаем CSV файл из интернета
    with urllib.request.urlopen(DATA_URL) as response:
        data = response.read().decode('utf-8')
    
    # Преобразуем текст в список строк CSV
    memory_file = StringIO(data)
    rows = csv.reader(memory_file, delimiter=",")
    all_contacts = list(rows)
    
    print("✅ Данные успешно загружены")
    
except Exception as e:
    print(f"❌ Ошибка загрузки данных: {e}")
    print("Проверьте подключение к интернету")
    exit(1)

# Отделяем заголовки от данных
headers = all_contacts[0]
contacts = all_contacts[1:]

print(f"📊 Найдено записей: {len(contacts)}")

# ====================== 1. ОБРАБОТКА ФИО ======================
print("\n🔧 Обрабатываем ФИО...")

for contact in contacts:
    # Объединяем первые три поля (фамилия, имя, отчество) в одну строку
    # и разбиваем по пробелам, чтобы получить отдельные части
    full_name = ' '.join(contact[:3]).split()
    
    # Распределяем части по полям в зависимости от количества слов
    if len(full_name) >= 3:
        # Фамилия, имя и отчество заполнены
        contact[LASTNAME] = full_name[0]
        contact[FIRSTNAME] = full_name[1]
        contact[PATRONYMIC] = full_name[2]
    elif len(full_name) == 2:
        # Только фамилия и имя
        contact[LASTNAME] = full_name[0]
        contact[FIRSTNAME] = full_name[1]
        contact[PATRONYMIC] = ''
    elif len(full_name) == 1:
        # Только фамилия
        contact[LASTNAME] = full_name[0]
        contact[FIRSTNAME] = ''
        contact[PATRONYMIC] = ''
    else:
        # Пустая запись
        contact[LASTNAME] = contact[FIRSTNAME] = contact[PATRONYMIC] = ''

print("✅ ФИО обработаны")

# ====================== 2. ФОРМАТИРОВАНИЕ ТЕЛЕФОНОВ ======================
print("🔧 Форматируем телефоны...")

# Шаблон для поиска номера телефона
# Находит: +7, 8, код оператора (3 цифры), остальные цифры
phone_pattern = re.compile(
    r'(\+7|8)?\s*\(?(\d{3})\)?\s*[-\s]?(\d{3})[-\s]?(\d{2})[-\s]?(\d{2})'
)

# Шаблон для поиска добавочного номера
extension_pattern = re.compile(r'[\(]?доб\.?\s*(\d+)[\)]?', re.IGNORECASE)

for contact in contacts:
    phone = contact[PHONE]
    if phone and phone.strip():
        # Ищем добавочный номер
        extension_match = extension_pattern.search(phone)
        
        # Ищем основной номер
        phone_match = phone_pattern.search(phone)
        
        if phone_match:
            # Извлекаем части номера (они гарантированно содержат только цифры)
            area_code = phone_match.group(2)   # код оператора
            first_part = phone_match.group(3)  # первые три цифры
            second_part = phone_match.group(4) # вторые две цифры
            third_part = phone_match.group(5)  # последние две цифры
            
            # Собираем номер в нужном формате
            formatted_phone = f'+7({area_code}){first_part}-{second_part}-{third_part}'
            
            # Добавляем добавочный номер, если он есть (без пробела после точки!)
            if extension_match:
                formatted_phone += f'доб.{extension_match.group(1)}'
            
            contact[PHONE] = formatted_phone

print("✅ Телефоны отформатированы")

# ====================== 3. ОБЪЕДИНЕНИЕ ДУБЛИКАТОВ ======================
print("🔧 Объединяем дубликаты...")

unique_contacts = {}

for contact in contacts:
    # Создаем ключ из фамилии и имени (в нижнем регистре, чтобы не зависеть от регистра)
    lastname = contact[LASTNAME].strip().lower() if contact[LASTNAME] else ''
    firstname = contact[FIRSTNAME].strip().lower() if contact[FIRSTNAME] else ''
    key = (lastname, firstname)
    
    # Пропускаем записи без фамилии и имени
    if not lastname or not firstname:
        continue
    
    if key not in unique_contacts:
        # Если такой записи еще нет - сохраняем
        unique_contacts[key] = contact.copy()
    else:
        # Если запись уже есть - дополняем пустые поля
        existing = unique_contacts[key]
        for i in range(len(contact)):
            # Если в существующей записи поле пустое, а в новой записи есть данные
            # то копируем данные из новой записи
            if existing[i] == '' and contact[i] != '':
                existing[i] = contact[i]
            # Важно: если в обоих записях есть данные, но они разные -
            # оставляем те, что были в существующей записи (не склеиваем!)

# Собираем результат: заголовки + уникальные записи
result = [headers] + list(unique_contacts.values())

print(f"✅ Дубликаты объединены")
print(f"📊 Было записей: {len(contacts)}, стало: {len(result)-1}")

# ====================== 4. ПРОВЕРКА КОЛИЧЕСТВА ======================
print("\n" + "="*50)
print("🔍 ПРОВЕРКА РЕЗУЛЬТАТА")
print("="*50)

expected = 8  # заголовок + 7 контактов
actual = len(result)

if actual == expected:
    print(f"✅ Количество строк: {actual} (заголовок + {actual-1} контактов) - ВЕРНО!")
else:
    print(f"❌ Количество строк: {actual} (должно быть {expected})")

# ====================== 5. СОХРАНЕНИЕ РЕЗУЛЬТАТА ======================
print("\n💾 Сохраняем результат...")

with open(OUTPUT_FILE, "w", encoding="utf-8", newline='') as f:
    writer = csv.writer(f, delimiter=',')
    writer.writerows(result)

print(f"✅ Результат сохранен в: {OUTPUT_FILE}")

# ====================== 6. ВЫВОД РЕЗУЛЬТАТА ======================
print("\n" + "="*50)
print("📋 ЧТО ПОЛУЧИЛОСЬ")
print("="*50)

for idx, contact in enumerate(result):
    if idx == 0:
        print(f"\n📌 ЗАГОЛОВКИ:")
        print(f"   {', '.join(contact)}")
    else:
        print(f"\n👤 КОНТАКТ {idx}:")
        print(f"   Фамилия:   {contact[LASTNAME]}")
        print(f"   Имя:       {contact[FIRSTNAME]}")
        print(f"   Отчество:  {contact[PATRONYMIC]}")
        print(f"   Организация: {contact[ORGANIZATION]}")
        if len(contact[POSITION]) > 50:
            print(f"   Должность: {contact[POSITION][:50]}...")
        else:
            print(f"   Должность: {contact[POSITION]}")
        print(f"   Телефон:   {contact[PHONE]}")
        print(f"   Email:     {contact[EMAIL]}")
    print("-"*50)

print(f"\n✅ Всего контактов: {len(result)-1}")
print(f"📁 Файл сохранен: {OUTPUT_FILE}")