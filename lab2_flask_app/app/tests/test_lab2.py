import os
import sys

import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import (  # noqa: E402
    COOKIE_NAME,
    COOKIE_VALUE,
    ERROR_INVALID_LENGTH,
    ERROR_INVALID_SYMBOLS,
    app,
    validate_and_format_phone,
)


@pytest.fixture()
def client():
    app.config.update(TESTING=True)
    with app.test_client() as client:
        yield client


def page_text(response):
    return response.get_data(as_text=True)


# Главная страница

def test_index_page_opens_and_contains_navigation_links(client):
    response = client.get("/")
    text = page_text(response)

    assert response.status_code == 200
    assert "Лабораторная работа 2" in text
    assert "/url-params/" in text
    assert "/headers/" in text
    assert "/cookies/" in text
    assert "/form-params/" in text
    assert "/phone/" in text


def test_footer_contains_student_name_and_group(client):
    response = client.get("/")
    text = page_text(response)

    assert "Кононов Святослав" in text
    assert "241-371" in text


# Параметры URL

def test_url_params_page_displays_all_query_parameters(client):
    response = client.get("/url-params/?name=Святослав&group=241-371&subject=Flask")
    text = page_text(response)

    assert response.status_code == 200
    assert "name" in text
    assert "Святослав" in text
    assert "group" in text
    assert "241-371" in text
    assert "subject" in text
    assert "Flask" in text


def test_url_params_page_displays_repeated_parameters(client):
    response = client.get("/url-params/?tag=python&tag=flask&tag=testing")
    text = page_text(response)

    assert response.status_code == 200
    assert text.count("tag") == 3
    assert "python" in text
    assert "flask" in text
    assert "testing" in text


def test_url_params_page_displays_message_when_no_params(client):
    response = client.get("/url-params/")
    text = page_text(response)

    assert response.status_code == 200
    assert "Параметры URL не переданы" in text


# Заголовки запроса

def test_headers_page_displays_custom_header_name_and_value(client):
    response = client.get("/headers/", headers={"X-Test-Header": "custom-value"})
    text = page_text(response)

    assert response.status_code == 200
    assert "X-Test-Header" in text
    assert "custom-value" in text


def test_headers_page_displays_multiple_custom_headers(client):
    response = client.get(
        "/headers/",
        headers={
            "X-Student": "Kononov",
            "X-Group": "241-371",
        },
    )
    text = page_text(response)

    assert response.status_code == 200
    assert "X-Student" in text
    assert "Kononov" in text
    assert "X-Group" in text
    assert "241-371" in text


# Cookie

def test_cookie_page_sets_cookie_when_cookie_is_absent(client):
    response = client.get("/cookies/")
    text = page_text(response)
    set_cookie_header = response.headers.get("Set-Cookie")

    assert response.status_code == 200
    assert "не был установлен" in text
    assert f"{COOKIE_NAME}={COOKIE_VALUE}" in set_cookie_header


def test_cookie_page_deletes_cookie_when_cookie_is_present(client):
    client.set_cookie(COOKIE_NAME, COOKIE_VALUE)
    response = client.get("/cookies/")
    text = page_text(response)
    set_cookie_header = response.headers.get("Set-Cookie")

    assert response.status_code == 200
    assert "был установлен ранее" in text
    assert "Сейчас он удалён" in text
    assert f"{COOKIE_NAME}=" in set_cookie_header
    assert "Max-Age=0" in set_cookie_header


def test_cookie_page_toggles_cookie_between_two_requests(client):
    first_response = client.get("/cookies/")
    second_response = client.get("/cookies/")

    assert "не был установлен" in page_text(first_response)
    assert "был установлен ранее" in page_text(second_response)
    assert "Max-Age=0" in second_response.headers.get("Set-Cookie")


# Параметры формы

def test_form_params_get_page_displays_form(client):
    response = client.get("/form-params/")
    text = page_text(response)

    assert response.status_code == 200
    assert 'method="post"' in text
    assert 'name="username"' in text
    assert 'name="email"' in text
    assert 'name="comment"' in text


def test_form_params_post_displays_submitted_values(client):
    response = client.post(
        "/form-params/",
        data={
            "username": "Святослав",
            "email": "student@example.com",
            "comment": "Тестовый комментарий",
        },
    )
    text = page_text(response)

    assert response.status_code == 200
    assert "Отправленные значения" in text
    assert "username" in text
    assert "Святослав" in text
    assert "email" in text
    assert "student@example.com" in text
    assert "comment" in text
    assert "Тестовый комментарий" in text


def test_form_params_post_empty_form_displays_empty_message(client):
    response = client.post("/form-params/", data={})
    text = page_text(response)

    assert response.status_code == 200
    assert "Форма была отправлена без данных" in text


# Проверка телефона: чистая функция

@pytest.mark.parametrize(
    "phone, expected",
    [
        ("+7 (123) 456-75-90", "8-123-456-75-90"),
        ("8(123)4567590", "8-123-456-75-90"),
        ("123.456.75.90", "8-123-456-75-90"),
        ("1234567590", "8-123-456-75-90"),
        ("8 999 111 22 33", "8-999-111-22-33"),
    ],
)
def test_validate_and_format_phone_accepts_valid_values(phone, expected):
    is_valid, formatted_phone, error = validate_and_format_phone(phone)

    assert is_valid is True
    assert formatted_phone == expected
    assert error is None


@pytest.mark.parametrize(
    "phone",
    [
        "12345",
        "8 123 456 75",
        "+7 123 456 75",
        "123456789012",
    ],
)
def test_validate_and_format_phone_rejects_invalid_digit_count(phone):
    is_valid, formatted_phone, error = validate_and_format_phone(phone)

    assert is_valid is False
    assert formatted_phone is None
    assert error == ERROR_INVALID_LENGTH


@pytest.mark.parametrize(
    "phone",
    [
        "+7 (123) abc-75-90",
        "8*123*456*75*90",
        "123/456/75/90",
    ],
)
def test_validate_and_format_phone_rejects_invalid_symbols(phone):
    is_valid, formatted_phone, error = validate_and_format_phone(phone)

    assert is_valid is False
    assert formatted_phone is None
    assert error == ERROR_INVALID_SYMBOLS


# Проверка телефона: страница

def test_phone_get_page_displays_form(client):
    response = client.get("/phone/")
    text = page_text(response)

    assert response.status_code == 200
    assert 'method="post"' in text
    assert 'name="phone"' in text
    assert "Проверить" in text


def test_phone_page_displays_formatted_phone_for_plus_seven_number(client):
    response = client.post("/phone/", data={"phone": "+7 (123) 456-75-90"})
    text = page_text(response)

    assert response.status_code == 200
    assert "Отформатированный номер" in text
    assert "8-123-456-75-90" in text
    assert "is-invalid" not in text
    assert "invalid-feedback" not in text


def test_phone_page_displays_formatted_phone_for_eight_number(client):
    response = client.post("/phone/", data={"phone": "8(123)4567590"})
    text = page_text(response)

    assert response.status_code == 200
    assert "8-123-456-75-90" in text


def test_phone_page_displays_formatted_phone_for_ten_digit_number(client):
    response = client.post("/phone/", data={"phone": "123.456.75.90"})
    text = page_text(response)

    assert response.status_code == 200
    assert "8-123-456-75-90" in text


def test_phone_page_displays_length_error_and_bootstrap_classes(client):
    response = client.post("/phone/", data={"phone": "12345"})
    text = page_text(response)

    assert response.status_code == 200
    assert ERROR_INVALID_LENGTH in text
    assert "is-invalid" in text
    assert "invalid-feedback" in text
    assert "Отформатированный номер" not in text


def test_phone_page_displays_symbols_error_and_bootstrap_classes(client):
    response = client.post("/phone/", data={"phone": "+7 (123) abc-75-90"})
    text = page_text(response)

    assert response.status_code == 200
    assert ERROR_INVALID_SYMBOLS in text
    assert "is-invalid" in text
    assert "invalid-feedback" in text
    assert "Отформатированный номер" not in text


def test_phone_page_preserves_entered_value_after_error(client):
    response = client.post("/phone/", data={"phone": "12345"})
    text = page_text(response)

    assert 'value="12345"' in text


# Неизвестная страница

def test_unknown_page_returns_404(client):
    response = client.get("/unknown-page/")
    text = page_text(response)

    assert response.status_code == 404
    assert "Ошибка 404" in text
