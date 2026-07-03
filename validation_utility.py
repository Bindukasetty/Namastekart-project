import csv
from datetime import datetime as dt

# Load Master Data
with open("product_master.csv", "r") as f:
    reader = csv.DictReader(f)
    product_master = [row for row in reader]

valid_products = {r["product_id"].strip() for r in product_master}
product_price_lookup = {r["product_id"].strip(): r["price"] for r in product_master}

def validate_records(input_list):
    valid_records = []
    invalid_records = []
    current_date = dt.now().date()
    
    for row in input_list:
        error = []
        row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}

        # Empty check
        for k, v in row.items():
            if v is None or v == "":
                error.append(f"{k} is empty")

        product_id = row.get("product_id")

        # Product check
        if product_id not in valid_products:
            error.append(f"product_id {product_id} not in master")
        else:
            # Sales validation
            quantity = int(row["quantity"])
            sales = int(row["sales"])
            price = int(product_price_lookup[product_id])

            if sales != quantity * price:
                error.append(f"sales mismatch: expected {quantity*price}, got {sales}")

        # City check
        if row.get("city") not in {"Mumbai", "Bangalore"}:
            error.append(f"invalid city {row.get('city')}")

        # Date check
        try:
            order_date = dt.strptime(row["order_date"], "%Y-%m-%d").date()
            if order_date > current_date:
                error.append(f"future date {row['order_date']}")
        except:
            error.append(f"invalid date format {row.get('order_date')}")

        # Split records
        if error:
            row["reject_reason"] = " | ".join(error)
            invalid_records.append(row)
        else:
            valid_records.append(row)

    return valid_records, invalid_records
