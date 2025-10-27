import google.generativeai as genai
import json
import pandas as pd
# 1️⃣ Configure your API key
genai.configure(api_key="AIzaSyDiE_k1InFRg2gqgC9ozIqV7Gu31aD9ZlY")

# 2️⃣ Initialize the Gemini model
model = genai.GenerativeModel("models/gemini-2.5-flash")

# 3️⃣ Define your prompt
prompt = """
Generate synthetic sales data for an e-commerce platform.
Include fields:
- date
- customer_id (Customer ###)
- order_total (in $USD)
For some orders, order_total should be negative.
Create data for 4 customers.
Output only valid JSON (a list of objects).
"""

# 4️⃣ Generate the response
response = model.generate_content(prompt)

# 5️⃣ Extract model output text and remove markdown
raw_output = response.text.strip().strip('`json')

# 6️⃣ Parse JSON safely
try:
    customer_data = json.loads(raw_output)
except json.JSONDecodeError:
    print("⚠️ Model output was not valid JSON. Here’s the raw output:\n")
    print(raw_output)
    raise


print(json.dumps(customer_data, indent=2))

df_reviews = pd.DataFrame(customer_data)
print(df_reviews)