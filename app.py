from flask import Flask, render_template, request

from insert_shipping_zone import create_shipping_zone_setup


app = Flask(__name__)


def parse_positive_integer(value, field_name):
    value = value.strip()
    if not value.isdigit():
        raise ValueError(f"{field_name} must be a whole number.")
    return int(value)


@app.route("/", methods=["GET", "POST"])
def dashboard():
    result = None
    error = None

    if request.method == "POST":
        try:
            carrier_id = parse_positive_integer(request.form.get("carrier_id", ""), "Carrier ID")
            area_id = parse_positive_integer(request.form.get("area_id", ""), "Area ID")

            if request.form.get("confirm_changes") != "yes":
                raise ValueError("Please confirm that you want to update the database.")

            result = create_shipping_zone_setup(carrier_id, area_id)
        except Exception as exc:
            error = str(exc)

    return render_template("index.html", result=result, error=error)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
