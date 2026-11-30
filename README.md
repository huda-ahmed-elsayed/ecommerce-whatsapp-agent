# Autonomous WhatsApp AI Agent for E-Commerce

An AI-powered WhatsApp shopping assistant that enables customers to browse products, check availability, manage shopping carts, and place orders through natural language conversations.

Built with **Python, Google Gemini, FastAPI, SQLAlchemy, SQLite, and Neonize**, this project demonstrates autonomous AI agent workflows, multi-tool function calling, and real-world backend integration.

## Project Overview

The Autonomous WhatsApp AI Agent provides a conversational shopping experience through WhatsApp.

Customers can interact with the assistant in **Arabic or English** to discover products, check stock availability, manage their shopping carts, and perform order operations without manually navigating an online store.

Powered by Google Gemini, the agent interprets customer requests, determines which backend operations are required, executes the appropriate Python tools, and generates responses based on actual backend results.

The system supports multi-step requests, allowing the agent to coordinate multiple tools within a single conversational interaction.

## Key Features

- **Natural Language Interaction:** Understands customer requests in Arabic and English.
- **Multi-Tool Function Calling:** Executes multiple backend operations in response to a single user request.
- **Product Discovery:** Lists product categories, searches products, and retrieves product details.
- **Inventory Availability:** Checks real product stock before confirming availability.
- **Shopping Cart Management:** Retrieves carts, adds products, removes items, and clears carts.
- **Order Management:** Supports checkout, order tracking, and order cancellation.
- **WhatsApp Integration:** Connects customers to the AI agent through Neonize.
- **REST API Integration:** Communicates with the e-commerce backend using HTTP requests.
- **Session Isolation:** Maintains separate conversation histories for individual customers.
- **Backend-Grounded Responses:** Uses backend data for product prices, stock availability, and order information rather than relying on generated assumptions.
- **Terminal Chat Simulator:** Allows testing the agent without connecting a WhatsApp account.

## System Architecture

The application consists of four main components:

1. **WhatsApp Interface (Neonize):** Receives incoming messages and delivers the agent's responses.
2. **AI Agent (Google Gemini):** Interprets customer requests, selects tools, and coordinates multi-step workflows.
3. **Python Tools Layer:** Defines ten functions that connect the AI agent to the backend.
4. **E-Commerce Backend (FastAPI):** Manages products, categories, shopping carts, and orders using SQLite.

### Request Flow

```text
Customer
   |
   v
WhatsApp (Neonize)
   |
   v
Google Gemini AI Agent
   |
   v
Python Function Tools
   |
   v
FastAPI REST API
   |
   v
SQLAlchemy + SQLite
   |
   v
Backend Results
   |
   v
AI-Generated Response
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Google Gemini 3.5 Flash Lite | AI reasoning and function calling |
| Google Gen AI SDK | Gemini API integration |
| FastAPI | E-commerce REST API |
| SQLAlchemy | Database ORM |
| SQLite | Relational database |
| Neonize | WhatsApp integration |
| Requests | HTTP communication with the backend |
| Python-dotenv | Environment variable management |

## Project Structure

```text
ecommerce-whatsapp-agent/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── seed_data.py
│
├── tools.py
├── agent.py
├── bot.py
├── simulate_chat.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

**Note:** The SQLite database is initialized locally and is not included in the repository. The `.env` file contains private configuration and must not be committed.

## AI Agent Tools

The agent exposes ten Python functions to Gemini:

| Tool | Description |
|---|---|
| `list_categories()` | Retrieves all available product categories. |
| `search_products()` | Searches products by keyword, category, and stock availability. |
| `get_product_details()` | Retrieves detailed information about a specific product. |
| `get_customer_cart()` | Retrieves a customer's shopping cart. |
| `add_item_to_cart()` | Adds a product to the customer's cart. |
| `remove_cart_item()` | Removes a specific cart item. |
| `clear_customer_cart()` | Clears all items from a customer's cart. |
| `checkout_cart()` | Processes the customer's checkout. |
| `track_order()` | Retrieves order details and status. |
| `cancel_order()` | Cancels an existing order. |

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- A Google Gemini API key
- WhatsApp account for live integration (optional when using the simulator)

### 1. Clone the Repository

```bash
git clone https://github.com/huda-ahmed-elsayed/ecommerce-whatsapp-agent.git
cd ecommerce-whatsapp-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a template.

Configure the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_API_VERSION=v1beta

BACKEND_URL=http://127.0.0.1:8000
REQUEST_TIMEOUT=30

WHATSAPP_SESSION_NAME=ecommerce_bot
```

Replace the placeholder with your own Gemini API key.

**Security:** Never commit `.env` or expose your API key publicly.

## Running the Application

The backend and the AI agent run in separate terminals.

### 1. Initialize the Database

Open a terminal from the project root:

```bash
cd backend
python seed_data.py
```

This creates the database tables and inserts the sample categories and products when the database has not already been seeded.

### 2. Start the Backend API

From the `backend` directory:

```bash
python -m uvicorn main:app --reload
```

The API will be available at:

- Backend: `http://127.0.0.1:8000`
- Interactive API documentation: `http://127.0.0.1:8000/docs`

Keep this terminal running.

### 3. Run the Terminal Chat Simulator

Open a second terminal from the project root and activate the virtual environment.

```bash
python simulate_chat.py
```

To specify a customer session:

```bash
python simulate_chat.py --customer demo-customer-001
```

Available simulator commands:

| Command | Description |
|---|---|
| `/help` | Displays available commands. |
| `/clear` | Clears the current conversation history. |
| `/exit` | Ends the chat session. |

The simulator provides a way to test the AI agent without connecting to WhatsApp.

### 4. Run the WhatsApp Bot

From the project root:

```bash
python bot.py
```

Follow the QR code authentication process when a new WhatsApp session needs to be linked.

**Important:** Use a dedicated test WhatsApp account for development and testing. The current bot processes incoming text messages from chats it receives, so avoid connecting a personal account.

## Example Multi-Tool Workflow

**Customer Request:**

> Hi! Can you check if the Gaming Monitor and the Noise Cancelling Headphones are available? If both are in stock, please add one of each to my cart and proceed with checkout using this shipping address: Cairo, Maadi.

**Agent Workflow:**

1. Searches for the Gaming Monitor.
2. Searches for the Noise Cancelling Headphones.
3. Checks their availability using backend data.
4. Adds one unit of each product to the customer's cart.
5. Executes checkout.
6. Returns the order confirmation and summary.

**Verified Test Result:**

- Both products were available.
- One unit of each product was added successfully.
- Checkout completed successfully.
- Order ID: `3`
- Total: `$429.98`
- Order status: `Pending`

The order was also verified through the backend API, including the order items, inventory updates, and cleared shopping cart.

## Demo

**[Watch the Project Demo](https://drive.google.com/file/d/1_ViW4RRGRlysmZcAHAsOrVbKCGhq4Pya/view?usp=sharing)**

The demonstration showcases the agent's conversational workflow, multi-tool execution, and backend operations.

## Security and Implementation Notes

- API keys and environment-specific configuration are stored in `.env`.
- `.env` and local database files are excluded from Git tracking.
- `.env.example` documents the required configuration variables.
- Customer conversation histories are isolated by customer identifier.
- Product availability, prices, and order information are retrieved from the backend.
- Backend errors are handled to avoid reporting unsuccessful operations as completed.

**Checkout note:** The provided starter backend does not persist the shipping address as an order database field. The address is passed to the checkout tool and used in the agent's confirmation response.

## Future Improvements

- Add persistent conversation history.
- Introduce customer authentication and chat access controls.
- Improve error recovery and monitoring.
- Extend product recommendation capabilities.
- Add more advanced order and customer management features.

---

**Capstone Project – AI Agents Development with Python**  
**Developed by:** 
**Huda Ahmed El-Sayed**