from datetime import date


def normalize_addresses(value: str) -> str:
    """
    Возвращает значение, в котором адрес приведен к нижнему регистру и очищен от пробелов по краям.
    """
    return value.strip().lower()


def add_short_body(email: dict) -> dict:
    """
    Возвращает email с новым ключом email["short_body"] —
    первые 10 символов тела письма + "...".
    """
    email['short_body'] = f'{email["body"][:10]}...'
    return email


def clean_body_text(body: str) -> str:
    """
    Заменяет табы и переводы строк на пробелы.
    """
    clean_body = body.replace('\t', ' ').replace('\n', ' ')
    return clean_body


def build_sent_text(email: dict) -> str:
    """
    Формирует текст письма.
    10. Сформировать итоговый текст письма
    """
    sent_text = f'''Кому: {email["recipient"]},  от {email["masked_sender"]}
    Тема: {email["subject"]}, дата {email["date"]}
    {email["short_body"]}
    {email["body"]}'''
    return sent_text


def mask_sender_email(login: str, domain: str) -> str:
    """
    Возвращает маску email: первые 2 символа логина + "***@" + домен.
    """
    masked_from = f'{login[:2]}***@{domain}'
    return masked_from


def check_empty_fields(subject: str, body: str) -> tuple[bool, bool]:
    """
    Возвращает кортеж (is_subject_empty, is_body_empty).
    True, если поле пустое.
    """
    is_subject_empty = not subject.strip()
    is_body_empty = not body.strip()
    return is_subject_empty, is_body_empty


def get_correct_email(email_list: list[str]) -> list[str]:
    """
    Возвращает список корректных email.
    """
    valid_emails = []
    valid_domains = [".com", ".ru", ".net"]

    for email in email_list:
        if "@" in email and any(email.endswith(domain) for domain in valid_domains):
            valid_emails.append(email)

    return valid_emails


def create_email(sender: str, recipient: str, subject: str, body: str) -> dict:
    """
    Создает словарь email с базовыми полями.
    """
    email = {
        "sender": sender,
        "recipient": recipient,
        "subject": subject,
        "body": body
    }
    return email


def add_send_date(email: dict) -> dict:
    """
    Возвращает email с добавленным ключом email["date"].
    """
    email["date"] = date.today().strftime("%Y-%m-%d")
    return email


def extract_login_domain(address: str) -> tuple[str, str]:
    """
    Возвращает логин и домен отправителя.
    Пример: "user@mail.ru" -> ("user", "mail.ru")
    """
    parts = address.split('@')
    if len(parts) != 2:
        return "", ""
    return parts[0], parts[1]


def sender_email(
        recipient_list: list[str],
        subject: str,
        message: str,
        *,
        sender="default@study.com"
) -> list[dict]:
    # 1. Проверить, что список получателей не пустой
    if not recipient_list:
        return []

    # 2. Проверить корректность email адресов
    valid_recipients = get_correct_email(recipient_list)
    valid_sender = get_correct_email([sender])

    if not valid_recipients or not valid_sender:
        return []

    # 3. Проверить заполненность темы и тела письма
    is_subject_empty, is_body_empty = check_empty_fields(subject, message)
    if is_body_empty or is_subject_empty:
        return []

    # 4. Исключить отправку самому себе
    # 5. Нормализовать все текстовые данные
    normalized_sender = normalize_addresses(sender)
    valid_recipient_list = []

    for recipient in valid_recipients:
        norm_recipient = normalize_addresses(recipient)
        if norm_recipient != normalized_sender:
            valid_recipient_list.append(norm_recipient)

    if not valid_recipient_list:
        return []

    normalized_subject = clean_body_text(subject)
    normalized_message = clean_body_text(message)

    # 6. Создать письмо для каждого получателя
    emails = []
    for recipient in valid_recipient_list:
        email = create_email(
            normalized_sender,
            recipient,
            normalized_subject,
            normalized_message
        )

        # 7. Добавить дату отправки
        email = add_send_date(email)

        # 8. Замаскировать email отправителя
        login, domain = extract_login_domain(normalized_sender)
        masked_sender = mask_sender_email(login, domain)
        email["masked_sender"] = masked_sender

        # 9. Создать короткую версию тела письма
        email = add_short_body(email)
        email["sent_text"] = build_sent_text(email)

        emails.append(email)

    return emails


# Тестовые данные
test_emails = [
    "user@gmail.com",
    "admin@company.ru",
    "test_123@service.net",
    "Example.User@domain.com",
    "default@study.com",
    " hello@corp.ru  ",
    "user@site.NET",
    "user@domain.coM",
    "user.name@domain.ru",
    "usergmail.com",
    "user@domain",
    "user@domain.org",
    "@mail.ru",
    "name@.com",
    "name@domain.comm",
    "",
    "   ",
]

# Запуск
emails = sender_email(
    test_emails,
    "Очень важно",
    "Отправь письмо 10 коллегам иначе следуюшие выходные проведешь за работой"
)

for email in emails:
    print(email["sent_text"])