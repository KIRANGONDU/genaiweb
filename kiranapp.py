import os
import json
import sqlite3
from flask import Flask, render_template, request
import google.generativeai as genai

# === Flask app setup ===
app = Flask(__name__)

# === Gemini API configuration ===
genai.configure(api_key="AIzaSyDiE_k1InFRg2gqgC9ozIqV7Gu31aD9ZlY")  # Replace with your Gemini API key

# === Step 1: Initialize database with realistic data ===
def initialize_database():
    if os.path.exists("example.db"):
        os.remove("example.db")
        print("Old database deleted.")

    conn = sqlite3.connect("example.db")
    cursor = conn.cursor()

    cursor.executescript("""
    DROP TABLE IF EXISTS sales;
    DROP TABLE IF EXISTS customer;

    CREATE TABLE customer (
        customer_id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        phone_number TEXT,
        gender TEXT,
        birth_date TEXT,
        city TEXT,
        income_level TEXT,
        loyalty_level TEXT,
        membership_points INTEGER,
        preferred_category TEXT,
        preferred_payment_method TEXT,
        referral_source TEXT,
        account_status TEXT,
        join_date TEXT,
        last_purchase_date TEXT
    );

    CREATE TABLE sales (
        sale_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product TEXT,
        category TEXT,
        quantity INTEGER,
        amount REAL,
        discount REAL,
        tax_amount REAL,
        final_amount REAL,
        payment_method TEXT,
        sales_channel TEXT,
        sale_date TEXT,
        delivery_date TEXT,
        delivery_status TEXT,
        return_requested TEXT,
        customer_rating REAL,
        shipping_city TEXT,
        sale_month TEXT GENERATED ALWAYS AS (STRFTIME('%Y-%m', sale_date)) VIRTUAL,
        FOREIGN KEY(customer_id) REFERENCES customer(customer_id)
    );

    -- 10 realistic customers
    INSERT INTO customer (name, email, phone_number, gender, birth_date, city, income_level, loyalty_level, membership_points, preferred_category, preferred_payment_method, referral_source, account_status, join_date)
    VALUES
    ('Alice Johnson', 'alice.j@example.com', '9876543210', 'Female', '1990-05-15', 'Hyderabad', 'High', 'Gold', 1500, 'Electronics', 'Credit Card', 'Google Ads', 'Active', '2023-01-10'),
    ('Bob Miller', 'bob.m@example.com', '8765432109', 'Male', '1985-11-22', 'Chennai', 'Medium', 'Silver', 850, 'Gadgets', 'UPI', 'Friend', 'Active', '2023-03-15'),
    ('Charlie Dsouza', 'charlie.d@example.com', '7654321098', 'Male', '1992-07-30', 'Bangalore', 'Low', 'Bronze', 300, 'Accessories', 'Cash', 'Social Media', 'Inactive', '2023-06-20'),
    ('Diana Prince', 'diana.p@example.com', '6543210987', 'Female', '1988-03-12', 'Mumbai', 'High', 'Gold', 2000, 'Photography', 'Credit Card', 'Google Ads', 'Active', '2023-02-05'),
    ('Ethan Smith', 'ethan.s@example.com', '9123456780', 'Male', '1995-09-20', 'Pune', 'Medium', 'Silver', 920, 'Fashion', 'UPI', 'Instagram', 'Active', '2023-04-02'),
    ('Fiona Lee', 'fiona.l@example.com', '9234567810', 'Female', '1993-01-28', 'Delhi', 'High', 'Gold', 2400, 'Beauty', 'Credit Card', 'Facebook', 'Active', '2023-03-22'),
    ('George Brown', 'george.b@example.com', '9345678120', 'Male', '1980-08-18', 'Hyderabad', 'Low', 'Bronze', 250, 'Groceries', 'Cash', 'Flyer', 'Inactive', '2023-05-10'),
    ('Hannah White', 'hannah.w@example.com', '9456781230', 'Female', '1998-10-25', 'Bangalore', 'Medium', 'Silver', 700, 'Home Decor', 'UPI', 'YouTube', 'Active', '2023-07-11'),
    ('Ian Black', 'ian.b@example.com', '9567812340', 'Male', '1991-12-05', 'Chennai', 'High', 'Gold', 1750, 'Fitness', 'Credit Card', 'Google Ads', 'Active', '2023-08-01'),
    ('Julia Green', 'julia.g@example.com', '9678123450', 'Female', '1996-06-14', 'Mumbai', 'High', 'Gold', 2100, 'Electronics', 'Debit Card', 'Friend', 'Active', '2023-09-09');

    -- 20 realistic sales
    INSERT INTO sales (customer_id, product, category, quantity, amount, discount, tax_amount, final_amount, payment_method, sales_channel, sale_date, delivery_date, delivery_status, return_requested, customer_rating, shipping_city)
    VALUES
    (1, 'Laptop', 'Electronics', 1, 1200, 50, 60, 1210, 'Credit Card', 'Online', '2023-01-12', '2023-01-15', 'Delivered', 'No', 5.0, 'Hyderabad'),
    (1, 'Wireless Mouse', 'Electronics', 2, 80, 5, 4, 79, 'UPI', 'App', '2023-02-10', '2023-02-12', 'Delivered', 'No', 4.8, 'Hyderabad'),
    (2, 'Smartphone', 'Gadgets', 1, 900, 0, 45, 945, 'UPI', 'Online', '2023-03-17', '2023-03-19', 'Delivered', 'No', 4.7, 'Chennai'),
    (2, 'Smartwatch', 'Gadgets', 1, 250, 10, 12, 252, 'UPI', 'App', '2023-04-03', '2023-04-06', 'Delivered', 'No', 4.4, 'Chennai'),
    (3, 'Headphones', 'Accessories', 2, 300, 15, 15, 300, 'Cash', 'In-store', '2023-06-21', '2023-06-23', 'Delivered', 'No', 4.1, 'Bangalore'),
    (3, 'Keyboard', 'Accessories', 1, 120, 5, 6, 121, 'Cash', 'Online', '2023-07-15', '2023-07-18', 'Delivered', 'No', 4.0, 'Bangalore'),
    (4, 'Camera', 'Photography', 1, 700, 50, 35, 685, 'Credit Card', 'Online', '2023-02-15', '2023-02-18', 'Returned', 'Yes', 2.0, 'Mumbai'),
    (4, 'Tripod', 'Photography', 2, 200, 0, 10, 210, 'UPI', 'App', '2023-02-18', '2023-02-22', 'Delivered', 'No', 4.7, 'Mumbai'),
    (5, 'T-shirt', 'Fashion', 3, 90, 5, 4, 89, 'UPI', 'Online', '2023-04-15', '2023-04-18', 'Delivered', 'No', 4.5, 'Pune'),
    (5, 'Jeans', 'Fashion', 2, 140, 10, 7, 137, 'UPI', 'Online', '2023-04-20', '2023-04-23', 'Delivered', 'No', 4.6, 'Pune'),
    (6, 'Lipstick', 'Beauty', 1, 25, 0, 1, 26, 'Credit Card', 'App', '2023-03-25', '2023-03-28', 'Delivered', 'No', 4.9, 'Delhi'),
    (6, 'Perfume', 'Beauty', 1, 60, 5, 3, 58, 'Credit Card', 'Online', '2023-04-10', '2023-04-13', 'Delivered', 'No', 5.0, 'Delhi'),
    (7, 'Rice Bag', 'Groceries', 2, 80, 0, 4, 84, 'Cash', 'In-store', '2023-05-15', '2023-05-17', 'Delivered', 'No', 3.9, 'Hyderabad'),
    (7, 'Cooking Oil', 'Groceries', 3, 60, 0, 3, 63, 'Cash', 'App', '2023-05-19', '2023-05-22', 'Delivered', 'No', 4.2, 'Hyderabad'),
    (8, 'Sofa Cover', 'Home Decor', 1, 50, 0, 2, 52, 'UPI', 'Online', '2023-07-18', '2023-07-21', 'Delivered', 'No', 4.6, 'Bangalore'),
    (8, 'Wall Clock', 'Home Decor', 2, 80, 5, 4, 79, 'UPI', 'App', '2023-07-25', '2023-07-28', 'Delivered', 'No', 4.8, 'Bangalore'),
    (9, 'Yoga Mat', 'Fitness', 1, 40, 0, 2, 42, 'Credit Card', 'Online', '2023-08-10', '2023-08-13', 'Delivered', 'No', 4.9, 'Chennai'),
    (9, 'Protein Powder', 'Fitness', 1, 90, 10, 4, 84, 'UPI', 'Online', '2023-08-15', '2023-08-17', 'Delivered', 'No', 4.8, 'Chennai'),
    (10, 'Smart TV', 'Electronics', 1, 1200, 100, 60, 1160, 'Debit Card', 'Online', '2023-09-15', '2023-09-19', 'Delivered', 'No', 5.0, 'Mumbai'),
    (10, 'Earbuds', 'Electronics', 1, 100, 5, 5, 100, 'Debit Card', 'App', '2023-09-20', '2023-09-22', 'Delivered', 'No', 4.9, 'Mumbai');

    -- update last purchase date
    UPDATE customer
    SET last_purchase_date = (
        SELECT MAX(s.sale_date) FROM sales s WHERE s.customer_id = customer.customer_id
    );
    """)

    conn.commit()
    conn.close()
    print(" Database initialized with 10")



# === Step 2: Gemini SQL generator with enhanced schema ===
def create_query(question):
    schema = """
    customer (
        customer_id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        phone_number TEXT,
        gender TEXT,
        birth_date TEXT,
        city TEXT,
        income_level TEXT,
        loyalty_level TEXT,
        membership_points INTEGER,
        preferred_category TEXT,
        preferred_payment_method TEXT,
        referral_source TEXT,
        account_status TEXT,
        join_date TEXT,
        last_purchase_date TEXT
    )

    sales (
        sale_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product TEXT,
        category TEXT,
        quantity INTEGER,
        amount REAL,
        discount REAL,
        tax_amount REAL,
        final_amount REAL,
        payment_method TEXT,
        sales_channel TEXT,
        sale_date TEXT,
        delivery_date TEXT,
        delivery_status TEXT,
        return_requested TEXT,
        customer_rating REAL,
        shipping_city TEXT,
        sale_month TEXT GENERATED ALWAYS AS (STRFTIME('%Y-%m', sale_date)) VIRTUAL,
        FOREIGN KEY(customer_id) REFERENCES customer(customer_id)
    )
    """

    prompt = f"""
    You are an expert SQL generator.
    Given the following SQLite schema, create a SQL query that correctly answers the question.
    Return ONLY a valid JSON object in this exact format:
    {{
        "query": "SELECT ..."
    }}

    Schema:
    {schema}

    Question:
    {question}
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    try:
        response_text = response.text.strip()
        response_text = response_text.replace("```json", "").replace("```", "").strip()
        data = json.loads(response_text)
        query = data.get("query", "")
        return query
    except Exception as e:
        print("JSON parse error:", e)
        print("Gemini raw output:\n", response.text)
        return ""


# === Step 3: Run SQL query and return results ===
def run_query(query):
    if not query:
        return "No valid SQL query generated."
    try:
        conn = sqlite3.connect("example.db")
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        return rows
    except Exception as e:
        return f"SQL Error: {e}"


# === Step 4: Interpret query results ===
def interpret_results(question, results):
    prompt = f"""
    Based on the following SQL query results, answer the user's question clearly and concisely.

    Results:
    {results}

    User's Question:
    {question}
    """
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()


# === Step 5: Main function for question-answering ===
def get_question_and_return_answer(question):
    print(f"\n User Question: {question}")
    query = create_query(question)
    print(f"\n Generated Query:\n{query}\n")
    results = run_query(query)
    print(f" Query Results:\n{results}\n")
    answer = interpret_results(question, results)
    print(f" Final Answer:\n{answer}\n")
    return answer


# === Flask routes ===
@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    if request.method == "POST":
        question = request.form["text"]
        result = get_question_and_return_answer(question)
    return render_template("index.html", result=result)


if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)
