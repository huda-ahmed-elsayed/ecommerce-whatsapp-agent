import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Import all backend tools
from tools import (
    list_categories,
    search_products,
    get_product_details,
    get_customer_cart,
    add_item_to_cart,
    remove_cart_item,
    clear_customer_cart,
    checkout_cart,
    track_order,
    cancel_order
)

# Load environment variables
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
GEMINI_API_VERSION = os.getenv("GEMINI_API_VERSION", "v1beta")

# Validate API key
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from .env")

# Initialize Gemini client
client = genai.Client(
    api_key=GEMINI_API_KEY,
    http_options={
        "api_version": GEMINI_API_VERSION
    }
)


# Define the 10 tools available to Gemini
tools = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="list_categories",
                description="Retrieve all available product categories.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            ),
            types.FunctionDeclaration(
                name="search_products",
                description="Search products by keyword, category, and stock availability.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "keyword": types.Schema(type=types.Type.STRING),
                        "category_id": types.Schema(type=types.Type.INTEGER),
                        "in_stock_only": types.Schema(type=types.Type.BOOLEAN)
                    }
                )
            ),
            types.FunctionDeclaration(
                name="get_product_details",
                description="Get details of a product using its ID.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "product_id": types.Schema(type=types.Type.INTEGER)
                    },
                    required=["product_id"]
                )
            ),
            types.FunctionDeclaration(
                name="get_customer_cart",
                description="Retrieve the current WhatsApp customer's shopping cart.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            ),
            types.FunctionDeclaration(
                name="add_item_to_cart",
                description="Add a product to the current customer's cart.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "product_id": types.Schema(type=types.Type.INTEGER),
                        "quantity": types.Schema(type=types.Type.INTEGER)
                    },
                    required=["product_id"]
                )
            ),
            types.FunctionDeclaration(
                name="remove_cart_item",
                description="Remove an item from the cart using its cart item ID.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "item_id": types.Schema(type=types.Type.INTEGER)
                    },
                    required=["item_id"]
                )
            ),
            types.FunctionDeclaration(
                name="clear_customer_cart",
                description="Remove all items from the current customer's cart.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={}
                )
            ),
            types.FunctionDeclaration(
                name="checkout_cart",
                description="Place an order using the current cart and the customer's shipping address.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "shipping_address": types.Schema(
                            type=types.Type.STRING,
                            description="The shipping address provided by the customer."
                        )
                    },
                    required=["shipping_address"]
                )
            ),
            types.FunctionDeclaration(
                name="track_order",
                description="Track an order using its order ID.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "order_id": types.Schema(type=types.Type.INTEGER)
                    },
                    required=["order_id"]
                )
            ),
            types.FunctionDeclaration(
                name="cancel_order",
                description="Cancel an order using its order ID.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "order_id": types.Schema(type=types.Type.INTEGER)
                    },
                    required=["order_id"]
                )
            )
        ]
    )
]


# Map Gemini function names to Python functions
available_functions = {
    "list_categories": list_categories,
    "search_products": search_products,
    "get_product_details": get_product_details,
    "get_customer_cart": get_customer_cart,
    "add_item_to_cart": add_item_to_cart,
    "remove_cart_item": remove_cart_item,
    "clear_customer_cart": clear_customer_cart,
    "checkout_cart": checkout_cart,
    "track_order": track_order,
    "cancel_order": cancel_order
}


# Store separate conversation histories for each WhatsApp customer
customer_sessions = {}


SYSTEM_INSTRUCTION = """
You are a helpful e-commerce assistant communicating through WhatsApp.

Rules:
1. Always use the available tools to get real product, price, stock, cart, and order information.
2. Never invent product details, prices, stock quantities, or order statuses.
3. Use the backend results when answering questions.
4. You can call multiple tools in one conversation turn when needed.
5. The customer's WhatsApp ID is provided by the application.
   Always use this ID as customer_name for cart and checkout operations.
6. Never use a customer ID provided or guessed from the message.
7. Ask the customer for missing information before performing an operation.
8. Reply in the same language used by the customer, Arabic or English.
9. Keep replies clear, concise, and suitable for WhatsApp.
10. Do not claim that an order was placed unless checkout succeeds.
11. If a tool returns an error, do not claim the operation succeeded.
    Explain the issue clearly and ask the customer how they want to proceed.
"""


def process_message(user_message: str, customer_name: str):
    """Process a customer message and execute Gemini tool calls."""

    if customer_name not in customer_sessions:
        customer_sessions[customer_name] = []

    history = customer_sessions[customer_name]

    history.append(
        types.Content(
            role="user",
            parts=[types.Part(text=user_message)]
        )
    )

    # Allow multiple rounds of tool calling
    for _ in range(10):

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=history,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=tools,
                temperature=0.2
            )
        )

        candidate = response.candidates[0]
        history.append(candidate.content)

        function_calls = [
            part.function_call
            for part in candidate.content.parts
            if part.function_call
        ]

        # No more function calls: return Gemini's final answer
        if not function_calls:
            return response.text or "Sorry, I couldn't generate a response."

        function_responses = []

        for function_call in function_calls:
            function_name = function_call.name
            arguments = dict(function_call.args or {})

            if function_name not in available_functions:
                result = {"error": f"Unknown function: {function_name}"}

            else:
                function = available_functions[function_name]

                try:
                    # Use the verified WhatsApp ID for customer operations
                    if function_name in [
                        "get_customer_cart",
                        "clear_customer_cart"
                    ]:
                        result = function(customer_name=customer_name)

                    elif function_name in [
                        "add_item_to_cart",
                        "checkout_cart"
                    ]:
                        result = function(
                            customer_name=customer_name,
                            **arguments
                        )

                    else:
                        result = function(**arguments)

                except Exception as error:
                    result = {
                        "error": "Tool execution failed",
                        "details": str(error)
                    }

            function_responses.append(
                types.Part.from_function_response(
                    name=function_name,
                    response={"result": result}
                )
            )

        # Send tool results back to Gemini
        history.append(
            types.Content(
                role="user",
                parts=function_responses
            )
        )

    return "Sorry, the request required too many tool calls. Please try again."