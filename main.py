from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

HTML ="""
<!DOCTYPE html>
<html>
<head>
    <title>Currency Converter</title>
    <style>
        body {
            background: linear-gradient(135deg, #89f7fe, #66a6ff);
            font-family: Arial, sans-serif;
            margin: 0;
            padding: 0;
        }

        .container {
            width: 100%;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .card {
            width: 90%;
            max-width: 750px;
            background: white;
            padding: 50px;
            border-radius: 20px;
            box-shadow: 0 15px 40px rgba(0,0,0,0.2);
            text-align: center;
        }

        h1 {
            font-size: 50px;
            margin-bottom: 10px;
            background: linear-gradient(90deg, #36d1dc, #5b86e5);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        h3 {
            color: #777;
            margin-bottom: 30px;
        }

        input, select {
            width: 100%;
            padding: 16px;
            margin: 12px 0;
            font-size: 18px;
            border-radius: 10px;
            border: 1px solid #ddd;
            background: #f9f9f9;
            color: #333;
            outline: none;
        }

        input:focus, select:focus {
            border-color: #5b86e5;
            background: #fff;
        }

        button {
            width: 100%;
            padding: 16px;
            margin-top: 20px;
            font-size: 20px;
            border-radius: 10px;
            border: none;
            background: linear-gradient(90deg, #36d1dc, #5b86e5);
            color: white;
            font-weight: bold;
            cursor: pointer;
            transition: 0.3s;
        }

        button:hover {
            transform: scale(1.05);
            opacity: 0.9;
        }

        .result {
            margin-top: 25px;
            font-size: 24px;
            color: #333;
            font-weight: bold;
        }
    </style>
</head>
<body>

<div class="container">
    <div class="card">
        <h1>Currency Converter</h1>
        <h3>Convert currencies instantly</h3>

        <form method="POST">
            <input type="number" name="amount" placeholder="Enter Amount" required>

            <select name="from_cur">
                {% for cur in currencies %}
                    <option value="{{cur}}" {% if "USD" in cur %}selected{% endif %}>{{cur}}</option>
                {% endfor %}
            </select>

            <select name="to_cur">
                {% for cur in currencies %}
                    <option value="{{cur}}" {% if "INR" in cur %}selected{% endif %}>{{cur}}</option>
                {% endfor %}
            </select>

            <button type="submit">CONVERT</button>
        </form>

        <div class="result">
            {{ result }}
        </div>
    </div>
</div>

</body>
</html>
"""

# Currency fetch
def get_all_currencies():
    try:
        url = "https://open.er-api.com/v6/latest/USD"
        response = requests.get(url, timeout=8)
        data = response.json()

        if data.get("result") != "success":
            raise Exception("API failed")

        currencies = sorted(data["rates"].keys())

        names = {
            "USD": "United States", "INR": "India", "EUR": "Eurozone",
            "GBP": "United Kingdom", "JPY": "Japan", "AUD": "Australia",
            "CAD": "Canada", "CHF": "Switzerland", "CNY": "China",
            "SGD": "Singapore", "AED": "UAE", "NZD": "New Zealand",
            "ZAR": "South Africa", "KRW": "South Korea"
        }

        formatted = []
        for cur in currencies:
            if cur in names:
                formatted.append(f"{cur} ({names[cur]})")
            else:
                formatted.append(cur)

        return formatted

    except Exception as e:
        print("Currency Load Error:", e)
        return ["USD (United States)", "INR (India)"]


@app.route("/", methods=["GET", "POST"])
def home():
    result = ""
    currencies = get_all_currencies()

    if request.method == "POST":
        try:
            amount = float(request.form["amount"])

            from_cur = request.form["from_cur"].split()[0]
            to_cur = request.form["to_cur"].split()[0]

            url = f"https://open.er-api.com/v6/latest/{from_cur}"
            response = requests.get(url, timeout=8)
            data = response.json()

            if data.get("result") == "success":
                rate = data["rates"].get(to_cur)
                if rate:
                    converted = round(amount * rate, 2)
                    result = f"{amount} {from_cur} = {converted} {to_cur}"
                else:
                    result = "Invalid currency"
            else:
                result = "API Error"

        except Exception as e:
            print("Error:", e)
            result = "Error occurred"

    return render_template_string(HTML, result=result, currencies=currencies)


if __name__ == "__main__":
    app.run(debug=True)