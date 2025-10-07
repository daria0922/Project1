from flask import Flask, flash, redirect, render_template, request, session, url_for

import products as db
import users


app = Flask(__name__, template_folder="templates")  # явно вказуємо папку
app.secret_key = "your-secret-key"

# створюємо таблицю (не чіпаємо clear_db!)
db.create_table()
users.create_users_table()


@app.route("/")
def index():
    products = db.get_all_products()
    return render_template("index.html", products=products)


@app.route("/new")
def new():
    new_items = db.get_new_products()
    return render_template("new.html", products=new_items)


# кошик
@app.route("/cart")
def view_cart():
    cart_items = []
    total_price = 0
    cart = session.get("cart", {})
    for product_id, quantity in cart.items():
        product = db.get_product(int(product_id))
        if product:
            cart_items.append(
                {
                    "id": product["id"],
                    "name": product["name"],
                    "price": product["price"],
                    "quantity": quantity,
                    "total": product["price"] * quantity,
                    "image_url": product["image_url"],
                    "is_new": product["is_new"],
                }
            )
            total_price += product["price"] * quantity
    return render_template("cart.html", cart_items=cart_items, total_price=total_price)


@app.route("/add_to_cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    if "cart" not in session:
        session["cart"] = {}
    quantity = int(request.form.get("quantity", 1))
    product = db.get_product(product_id)
    if not product or quantity < 1:
        return render_template("error.html", error="Неможливо додати продукт"), 400
    session["cart"][str(product_id)] = session["cart"].get(str(product_id), 0) + quantity
    session.modified = True
    flash(f"Додано {product['name']} ({quantity} шт.) до кошика!", "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/remove_from_cart/<int:product_id>")
def remove_from_cart(product_id):
    if "cart" in session:
        session["cart"].pop(str(product_id), None)
        session.modified = True
    flash("Продукт видалено з кошика!", "success")
    return redirect(url_for("view_cart"))


# маршрут для помилок
@app.errorhandler(404)
def page_not_found(e):
    return render_template("error.html", error="Сторінку не знайдено"), 404


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if users.get_user_by_username(username):
            flash("Користувач з таким ім'ям вже існує!")
            return redirect(url_for("register"))

        users.register_user(username, password)

        # Відразу авторизуємо користувача
        session["username"] = username
        flash("Реєстрація успішна! Ви увійшли в акаунт.")
        return redirect(url_for("account"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = users.get_user_by_username(username)
        if user and users.verify_password(user["password"], password):
            session["username"] = username
            flash("Вхід виконано успішно!")
            return redirect(url_for("account"))
        else:
            flash("Неправильне ім'я користувача або пароль!")
            return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Ви вийшли з акаунту.")
    return redirect(url_for("index"))

@app.route("/account")
def account():
    print("Session username:", session.get("username"))  # <-- перевірка
    if "username" not in session:
        flash("Будь ласка, увійдіть у свій акаунт.")
        return redirect(url_for("login"))
    return render_template("account.html", username=session["username"])


@app.route("/no_purchases")
def no_purchases():
    flash("Ще немає покупок.")
    return redirect(url_for("account"))

@app.route("/no_bonuses")
def no_bonuses():
    flash("Ще немає бонусів.")
    return redirect(url_for("account"))

@app.route("/no_promocodes")
def no_promocodes():
    flash("У вас поки немає промокодів.")
    return redirect(url_for("account"))




if __name__ == "__main__":
    app.run(debug=True)
