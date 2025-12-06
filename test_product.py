import requests
import json

# The URL of your running Flask agent
AGENT_URL = "http://localhost:5000/create-enhanced-product"

# Sample product data (this is what your importer program would typically extract)
sample_product_data = {
    "title": "Stylish Men's Leather Wallet",
    "body_html": "A high-quality leather wallet for men. Features multiple card slots and a coin pocket. Durable and elegant.",
    "vendor": "Luxury Leather Goods",
    "product_type": "Accessories",
    "images": [
        # You would typically have image URLs here
        # {"src": "http://example.com/image1.jpg"},
        # {"src": "http://example.com/image2.jpg"},
    ],
    "variants": [
        {
            "option1": "Black",
            "price": "25.00",
            "sku": "WL001-BLK"
        },
        {
            "option1": "Brown",
            "price": "25.00",
            "sku": "WL001-BRN"
        }
    ]
}

def send_product_to_agent(product_data):
    try:
        response = requests.post(AGENT_URL, json=product_data)
        response.raise_for_status()  # Raise an exception for HTTP errors (4xx or 5xx)
        
        print("Response from agent:")
        print(json.dumps(response.json(), indent=4))
        
    except requests.exceptions.HTTPError as errh:
        print(f"Http Error: {errh}")
        print(f"Response body: {errh.response.text}")
    except requests.exceptions.ConnectionError as errc:
        print(f"Error Connecting: {errc}")
    except requests.exceptions.Timeout as errt:
        print(f"Timeout Error: {errt}")
    except requests.exceptions.RequestException as err:
        print(f"Oops: Something Else {err}")

if __name__ == "__main__":
    print("Sending sample product data to the agent...")
    send_product_to_agent(sample_product_data)
