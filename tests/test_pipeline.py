import pandas as pd

from pipeline import clean_sales_data


def test_clean_sales_data_normalizes_and_drops_invalid_records():
    raw = pd.DataFrame(
        {
            "OrderDate": ["2020-05-31", "2020/06/01", None],
            "OrderID": [5136486, 5136457, None],
            "Delivery Date": ["2020-06-04", "2020-06-01", "2020-06-02"],
            "CustomerID": [230569424, 230568182, 230563788],
            "Customer Age": [" 57 ", "-2", "40"],
            "Customer Gender": ["m", "F", "x"],
            "Location": [" western ", "Weija", ""],
            "Zone": [" zone 3 ", "Zone 2", "Zone 1"],
            "Delivery Type": ["Express", "standard delivery", "   "],
            "Product Category": ["Fashion", "Health and beauty", "Phones and Tablet"],
            "SubCategory": ["Girl's fashion", "Medical supplies and equipment", "Mobile phones"],
            "Product": [" Dress ", "Blood Pressure Monitor", "Samsung A3"],
            "Unit Price": [147, 131, 148],
            "Shipping Fee": [10, -1, 7],
            "Order Quantity": [2, 7, 0],
            "Sale Price": [196, 183, 291],
            "Status": ["Delivered", "returned", "pending"],
            "Reason": ["", "", ""],
            "Rating": [2, 2, 1],
        }
    )

    cleaned = clean_sales_data(raw)

    assert cleaned.shape[0] == 2
    assert cleaned.iloc[0]["Location"] == "Western"
    assert cleaned.iloc[0]["Customer Gender"] == "M"
    assert cleaned.iloc[1]["Status"] == "Returned"
    assert isinstance(cleaned.iloc[1]["OrderDate"], pd.Timestamp)
    assert cleaned["Shipping Fee"].ge(0).all()


def test_clean_sales_data_handles_missing_optional_columns():
    raw = pd.DataFrame(
        {
            "OrderDate": ["2020-05-31", None],
            "OrderID": [5136486, 5136457],
            "CustomerID": [230569424, 230568182],
            "Customer Age": ["57", "40"],
        }
    )

    cleaned = clean_sales_data(raw)

    assert cleaned.shape[0] == 1
    assert cleaned.iloc[0]["OrderID"] == 5136486
