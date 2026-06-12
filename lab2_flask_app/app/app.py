import re
from flask import Flask, make_response, redirect, render_template, request, url_for

app = Flask(__name__)

COOKIE_NAME = "lab2_user_cookie"
COOKIE_VALUE = "flask_lab_2"

PHONE_ALLOWED_RE = re.compile(r"^[0-9\s().+\-]*$")
ERROR_INVALID_LENGTH = "Недопустимый ввод. Неверное количество цифр."
ERROR_INVALID_SYMBOLS = "Недопустимый ввод. В номере телефона встречаются недопустимые символы."


def validate_and_format_phone(phone: str) -> tuple[bool, str | None, str | None]:
    """Validate a phone number and return (is_valid, formatted_phone, error_message)."""
    phone = phone or ""

    if not PHONE_ALLOWED_RE.fullmatch(phone):
        return False, None, ERROR_INVALID_SYMBOLS

    digits = "".join(ch for ch in phone if ch.isdigit())
    normalized_input = phone.strip()

    if normalized_input.startswith("+7") or normalized_input.startswith("8"):
        expected_digits_count = 11
    else:
        expected_digits_count = 10

    if len(digits) != expected_digits_count:
        return False, None, ERROR_INVALID_LENGTH

    if expected_digits_count == 11:
        local_digits = digits[1:]
    else:
        local_digits = digits

    formatted_phone = (
        f"8-{local_digits[0:3]}-{local_digits[3:6]}-"
        f"{local_digits[6:8]}-{local_digits[8:10]}"
    )
    return True, formatted_phone, None


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/url-params/")
def url_params():
    params = [(key, request.args.getlist(key)) for key in request.args.keys()]
    return render_template("url_params.html", params=params)


@app.route("/headers/")
def headers():
    headers_items = list(request.headers.items())
    return render_template("headers.html", headers=headers_items)


@app.route("/cookies/")
def cookies():
    current_cookie = request.cookies.get(COOKIE_NAME)
    response = make_response(
        render_template(
            "cookies.html",
            cookie_name=COOKIE_NAME,
            cookie_value=current_cookie,
            cookie_was_present=current_cookie is not None,
        )
    )

    if current_cookie is None:
        response.set_cookie(COOKIE_NAME, COOKIE_VALUE, max_age=60 * 60 * 24 * 7)
    else:
        response.delete_cookie(COOKIE_NAME)

    return response


@app.route("/form-params/", methods=["GET", "POST"])
def form_params():
    submitted_data = []

    if request.method == "POST":
        submitted_data = [(key, request.form.getlist(key)) for key in request.form.keys()]

    return render_template(
        "form_params.html",
        submitted_data=submitted_data,
        was_submitted=request.method == "POST",
    )


@app.route("/phone/", methods=["GET", "POST"])
def phone():
    phone_value = ""
    error = None
    formatted_phone = None

    if request.method == "POST":
        phone_value = request.form.get("phone", "")
        is_valid, formatted_phone, error = validate_and_format_phone(phone_value)
        if not is_valid:
            formatted_phone = None

    return render_template(
        "phone.html",
        phone=phone_value,
        error=error,
        formatted_phone=formatted_phone,
    )


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
