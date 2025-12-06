import os
import json

# We are commenting out shopify library to avoid errors during local testing
# import shopify 
import google.generativeai as genai
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Configuration ---
# All Shopify related credentials are commented out for local-only testing.
# SHOPIFY_API_KEY = os.getenv("SHOPIFY_API_KEY")
# SHOPIFY_API_PASSWORD = os.getenv("SHOPIFY_API_PASSWORD")
# SHOPIFY_STORE_NAME = os.("SHOPIFY_STORE_NAME")
# SHOPIFY_STORE_NAME = os.getenv("SHOPIFY_STORE_NAME")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# --- Local Test Mode ---
# We force the application to run in local test mode.
LOCAL_TEST_MODE = True

# --- Flask App Initialization ---
app = Flask(__name__)

# --- Shopify API Setup is completely commented out for local testing ---
# shop_url = f"https://{SHOPIFY_API_KEY}:{SHOPIFY_API_PASSWORD}@{SHOPIFY_STORE_NAME}.myshopify.com/admin/api/{SHOPIFY_API_VERSION}"
# shopify.ShopifyResource.set_site(shop_url)

print("--- RUNNING IN PURE LOCAL TEST MODE ---")
print("Shopify integration is disabled. The app will simulate Shopify creation by printing to the console.")


# --- Google Gemini API Setup ---
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-1.5-flash-latest')
else:
    print("Warning: GEMINI_API_KEY not found in .env file. The app will not be able to enhance products.")
    gemini_model = None

def enhance_product_with_gemini(product_title, product_description, product_type, vendor):
    """
    Uses the Gemini API to enhance a product's title, description, and tags.
    For local testing (when GEMINI_API_KEY is not set), return a simulated enhancement.
    """
    # Local simulated fallback when gemini_model is not configured
    if not gemini_model:
        if LOCAL_TEST_MODE:
            print("Info: Using simulated Gemini enhancement (LOCAL_TEST_MODE).")
            simulated = {
                "new_title": f"{product_title} — Enhanced (Test)",
                "new_description_html": (
                    f"<h2>About {product_title}</h2>"
                    f"<p>{product_description}</p>"
                    "<h3>Key Benefits</h3>"
                    "<ul>"
                    "<li>High quality</li>"
                    "<li>Locally tailored description</li>"
                    "<li>Good value</li>"
                    "</ul>"
                ),
                "seo_tags": ", ".join(
                    [t.strip() for t in f"{product_title}, {product_type}, {vendor}".split(",") if t.strip()]
                )
            }
            return simulated
        else:
            print("Error: Gemini model not configured and not in LOCAL_TEST_MODE.")
            return None

    try:
        prompt = f"""
        You are a Shopify product expert specializing in marketing and SEO for a local audience in Pakistan.
        Your task is to take a product's basic information and make it compelling and ready for sale.

        Analyze the following product:
        - Original Title: "{product_title}"
        - Original Description: "{product_description}"
        - Product Type: "{product_type}"
        - Vendor: "{vendor}"

        Now, please generate the following in JSON format:
        1.  "new_title": A new, catchy, and SEO-friendly title. The title should be engaging for Pakistani customers.
        2.  "new_description_html": A rewritten, detailed, and persuasive product description in HTML format. Use headings (h2, h3), paragraphs (p), and bullet points (ul, li) to structure it well. Highlight the key benefits for a local customer.
        3.  "seo_tags": A comma-separated string of relevant SEO keywords (tags) for the product.

        Provide only the JSON object in your response.
        """
        
        response = gemini_model.generate_content(prompt)
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '')
        return json.loads(cleaned_response)

    except Exception as e:
        print(f"An error occurred with the Gemini API: {e}")
        return None

@app.route('/create-enhanced-product', methods=['POST'])
def create_enhanced_product():
    """
    API endpoint to receive product data, enhance it, and print the result to the console.
    """
    try:
        product_data = request.json
        if not product_data:
            return jsonify({"error": "No product data received"}), 400

        original_title = product_data.get('title')
        print(f"\nReceived product to enhance: {original_title}")

        enhanced_content = enhance_product_with_gemini(
            original_title,
            product_data.get('body_html', ''),
            product_data.get('product_type', ''),
            product_data.get('vendor', '')
        )

        if not enhanced_content:
            return jsonify({"error": "Failed to get enhanced content from Gemini"}), 500
        
        # In local mode, we always just print the result
        print("\n--- LOCAL TEST: SIMULATING SHOPIFY PRODUCT CREATION ---")
        
        simulated_product = {
            "title": enhanced_content.get('new_title'),
            "body_html": enhanced_content.get('new_description_html'),
            "tags": enhanced_content.get('seo_tags'),
            "vendor": product_data.get('vendor'),
            "product_type": product_data.get('product_type'),
            "images": product_data.get('images', []),
            "variants": product_data.get('variants', []),
            "published": False
        }
        
        print(json.dumps(simulated_product, indent=4))
        print("--- SIMULATION END ---")
        
        return jsonify({
            "success": True, 
            "mode": "local_test", 
            "message": "Product enhanced and printed to console.",
            "enhanced_product": simulated_product
        }), 200

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)



    