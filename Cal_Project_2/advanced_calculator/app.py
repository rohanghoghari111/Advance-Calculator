from flask import Flask, render_template, request
import math

app = Flask(__name__)

# ---------------- FINANCIAL CALCULATIONS ----------------
def simple_interest(p, r, t):
    return round((p * r * t) / 100, 2)

def compound_interest(p, r, t):
    amount = p * ((1 + (r / 100)) ** t)
    return round(amount - p, 2)

def emi(principal, rate, months):
    if principal <= 0 or rate <= 0 or months <= 0:
        raise ValueError("Principal, Rate, and Time must be positive for EMI.")
    r = rate / (12 * 100)  # monthly rate
    emi_val = (principal * r * (1 + r) ** months) / ((1 + r) ** months - 1)
    return round(emi_val, 2)

# ---------------- SAFE EXPRESSION EVALUATION ----------------
def safe_eval(expr):
    allowed_names = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "pi": math.pi,
        "e": math.e,
    }
    allowed_chars = "0123456789+-*/().% abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    for ch in expr:
        if ch not in allowed_chars:
            raise ValueError(f"Invalid character found: '{ch}'")
    if "//" in expr or "**/" in expr:
        raise ValueError("Invalid operator in expression!")

    try:
        result = eval(expr, {"__builtins__": None}, allowed_names)
    except ZeroDivisionError:
        return "Cannot divide by zero!"
    except Exception:
        raise ValueError("Invalid mathematical expression!")
    return round(result, 4)

# ---------------- HELPERS ----------------
def get_float(field_name):
    value = request.form.get(field_name)
    if value is None or value.strip() == "":
        raise ValueError(f"{field_name.upper()} is required")
    try:
        val = float(value)
        if val < 0:
            raise ValueError(f"{field_name.upper()} cannot be negative")
        return val
    except ValueError:
        raise ValueError(f"{field_name.upper()} must be a valid number")

# ---------------- ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    operation = None
    expression = None
    formula_hint = None
    p = r = t = None

    if request.method == "POST":
        try:
            operation = request.form.get("operation")

            # ----- BASIC CALCULATOR -----
            if operation == "basic_calc":
                expression = request.form.get("expression", "")
                if not expression.strip():
                    raise ValueError("Enter a valid expression!")
                result = safe_eval(expression)
                formula_hint = f"Expression: {expression}"

            # ----- FINANCIAL CALCULATIONS -----
            elif operation in ["simple_interest", "compound_interest", "emi"]:
                p = get_float("p")
                r = get_float("r")
                t = get_float("t")

                if operation == "simple_interest":
                    formula_hint = f"SI = (P*R*T)/100 = ({p} * {r} * {t}) / 100"
                    result = simple_interest(p, r, t)

                elif operation == "compound_interest":
                    formula_hint = f"CI = P*((1+R/100)^T) - P"
                    result = compound_interest(p, r, t)

                elif operation == "emi":
                    formula_hint = "EMI = [P*r*(1+r)^n] / [(1+r)^n - 1]"
                    result = emi(p, r, t)  # t is months in your HTML now

            else:
                error = "Invalid operation selected!"

        except Exception as e:
            error = f"Error: {str(e)}"

    return render_template(
        "index.html",
        result=result,
        error=error,
        operation=operation,
        p=p,
        r=r,
        t=t,
        expression=expression,
        formula_hint=formula_hint
    )

# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True)
