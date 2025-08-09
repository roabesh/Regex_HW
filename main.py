import csv
import re
from pprint import pprint


def normalize_names(contacts):
    """
    Приводит ФИО к стандартному виду в соответствующих полях.
    """
    for contact in contacts[1:]:
        full_name = " ".join(contact[:3]).split()
        if len(full_name) > 0:
            contact[0] = full_name[0]
        if len(full_name) > 1:
            contact[1] = full_name[1]
        else:
            contact[1] = ""
        if len(full_name) > 2:
            contact[2] = full_name[2]
        else:
            contact[2] = ""
    return contacts


def normalize_phones(contacts):
    """
    Приводит номера телефонов к формату +7(999)999-99-99 доб.9999.
    """
    phone_pattern = re.compile(
        r"(\+7|8)[\s-]*\(?(\d{3})\)?[\s-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})(?:\s*\(?доб\.\s*(\d+)\)?)?"
    )
    substitution_pattern = r"+7(\2)\3-\4-\5"

    for contact in contacts[1:]:
        if contact[5]:
            # Используем re.sub для форматирования основной части номера
            formatted_phone = phone_pattern.sub(substitution_pattern, contact[5])
            
            # Ищем и добавляем добавочный номер, если он есть
            ext_match = re.search(r"доб\.\s*(\d+)", contact[5])
            if ext_match:
                # В `re.sub` выше, добавочный номер не включается в результат,
                # поэтому мы добавляем его отдельно.
                # Удаляем старый формат и добавляем новый
                base_phone = phone_pattern.sub(substitution_pattern, re.sub(r'\s*\(?доб\..*', '', contact[5]))
                contact[5] = f"{base_phone} доб.{ext_match.group(1)}"
            else:
                contact[5] = formatted_phone


    return contacts


def merge_duplicates(contacts):
    """
    Объединяет дублирующиеся записи по имени и фамилии.
    """
    header = contacts[0]
    contacts_dict = {}
    for contact in contacts[1:]:
        key = (contact[0], contact[1])
        if key not in contacts_dict:
            contacts_dict[key] = contact
        else:
            existing_contact = contacts_dict[key]
            for i in range(len(existing_contact)):
                if not existing_contact[i] and contact[i]:
                    existing_contact[i] = contact[i]

    merged_list = [header] + list(contacts_dict.values())
    return merged_list


if __name__ == "__main__":
    # 1. Читаем адресную книгу
    with open("phonebook_raw.csv", encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=",")
        contacts_list = list(rows)

    # 2. Выполняем обработку
    contacts_list = normalize_names(contacts_list)
    contacts_list = normalize_phones(contacts_list)
    final_contacts = merge_duplicates(contacts_list)

    # 3. Сохраняем результат
    with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
        datawriter = csv.writer(f, delimiter=',')
        datawriter.writerows(final_contacts)

    print("Обработка завершена. Результат в файле phonebook.csv")
    print("Содержимое итогового файла:")
    with open("phonebook.csv", encoding="utf-8") as f:
        print(f.read())