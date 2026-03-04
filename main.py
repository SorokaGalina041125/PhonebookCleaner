"""
PhonebookCleaner - очистка адресной книги
Учебный проект по обработке данных

Данные загружаются напрямую из репозитория Netology:
https://github.com/netology-code/py-homeworks-advanced/blob/master/5.Regexp/phonebook_raw.csv
"""

import csv
import re
import os
import urllib.request
from io import StringIO

# ====================== НАСТРОЙКИ ======================
# URL с исходными данными (прямая ссылка на RAW файл)
RAW_DATA_URL = "https://raw.githubusercontent.com/netology-code/py-homeworks-advanced/master/5.Regexp/phonebook_raw.csv"

# Локальный файл для результата
OUTPUT_FILE = "phonebook.csv"

# ====================== ЗАГРУЗКА ДАННЫХ ======================
print("📂 Загружаем данные из:", RAW_DATA_URL)

try:
    # Загружаем CSV файл из GitHub
    with urllib.request.urlopen(RAW_DATA_URL) as response:
        data = response.read().decode('utf-8')
    
    # Преобразуем в список строк
    csv_file = StringIO(data)
    rows = csv.reader(csv_file, delimiter=",")
    contacts_list = list(rows)
    
    print(f"✅ Данные успешно загружены")
    
except Exception as e:
    print(f"❌ Ошибка загрузки данных: {e}")
    print("Проверьте подключение к интернету или ссылку на файл")
    exit(1)

# Сохраняем заголовки и данные
headers = contacts_list[0]
contacts = contacts_list[1:]

print(f"📊 Найдено записей: {len(contacts)}")

# ====================== 1. ОБРАБОТКА ФИО ======================
print("\n🔧 Обработка ФИО...")

for contact in contacts:
    # Объединяем первые три поля и разбиваем по пробелам
    full_name = ' '.join(contact[:3]).split()
    
    if len(full_name) >= 3:
        contact[0] = full_name[0]  # lastname
        contact[1] = full_name[1]  # firstname
        contact[2] = full_name[2]  # surname
    elif len(full_name) == 2:
        contact[0] = full_name[0]
        contact[1] = full_name[1]
        contact[2] = ''
    elif len(full_name) == 1:
        contact[0] = full_name[0]
        contact[1] = ''
        contact[2] = ''
    else:
        contact[0] = contact[1] = contact[2] = ''

print("✅ ФИО обработаны")

# ====================== 2. ФОРМАТИРОВАНИЕ ТЕЛЕФОНОВ ======================
print("🔧 Форматирование телефонов...")

phone_pattern = r'(\+7|8)?\s*\(?(\d{3})\)?\s*[-\s]?(\d{3})[-\s]?(\d{2})[-\s]?(\d{2})'
extension_pattern = r'[\(]?доб\.?\s*(\d+)[\)]?'

for contact in contacts:
    phone = contact[5]
    if phone and phone.strip():
        extension = re.search(extension_pattern, phone, re.IGNORECASE)
        formatted_phone = re.sub(phone_pattern, r'+7(\2)\3-\4-\5', phone)
        formatted_phone = re.sub(r'\s*[\(]?доб\.?\s*\d+[\)]?\s*', '', formatted_phone)
        
        if extension:
            formatted_phone += f' доб.{extension.group(1)}'  # без пробела после точки!
        
        contact[5] = formatted_phone

print("✅ Телефоны отформатированы")

# ====================== 3. ОБЪЕДИНЕНИЕ ДУБЛИКАТОВ ======================
print("🔧 Объединение дубликатов...")

unique_contacts = {}

for contact in contacts:
    lastname = contact[0].strip().lower() if contact[0] else ''
    firstname = contact[1].strip().lower() if contact[1] else ''
    key = (lastname, firstname)
    
    if not lastname or not firstname:
        continue
    
    if key not in unique_contacts:
        unique_contacts[key] = contact.copy()
    else:
        existing = unique_contacts[key]
        for i in range(len(contact)):
            if existing[i] == '' and contact[i] != '':
                existing[i] = contact[i]
            elif i in [5, 6] and existing[i] != '' and contact[i] != '' and existing[i] != contact[i]:
                existing[i] = f"{existing[i]}, {contact[i]}"

result_contacts = [headers] + list(unique_contacts.values())

print(f"✅ Дубликаты объединены")
print(f"📊 Было записей: {len(contacts)}, стало: {len(result_contacts)-1}")

# ====================== 4. ПРОВЕРКА КОЛИЧЕСТВА ======================
print("\n" + "="*50)
print("🔍 ПРОВЕРКА РЕЗУЛЬТАТА")
print("="*50)

expected = 8
actual = len(result_contacts)

if actual == expected:
    print(f"✅ Количество строк: {actual} - ВЕРНО!")
else:
    print(f"❌ Количество строк: {actual} (должно быть {expected})")

# ====================== 5. СОХРАНЕНИЕ РЕЗУЛЬТАТА ======================
print("\n💾 Сохранение результата...")

with open(OUTPUT_FILE, "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(result_contacts)

print(f"✅ Результат сохранен в: {OUTPUT_FILE}")

# ====================== 6. ВЫВОД РЕЗУЛЬТАТА ======================
print("\n" + "="*50)
print("📋 РЕЗУЛЬТИРУЮЩИЕ ДАННЫЕ")
print("="*50)

for i, contact in enumerate(result_contacts):
    if i == 0:
        print(f"\n📌 ЗАГОЛОВОК: {', '.join(contact)}")
    else:
        print(f"\n👤 КОНТАКТ {i}:")
        print(f"   Фамилия:  {contact[0]}")
        print(f"   Имя:      {contact[1]}")
        print(f"   Отчество: {contact[2]}")
        print(f"   Орг:      {contact[3]}")
        print(f"   Телефон:  {contact[5]}")
        print(f"   Email:    {contact[6]}")
    print("-"*50)

print(f"\n✅ Всего контактов: {len(result_contacts)-1}")