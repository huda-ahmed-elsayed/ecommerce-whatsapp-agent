import os
import logging

from dotenv import load_dotenv
from neonize import extract_text
from neonize.client import NewClient
from neonize.events import ConnectedEv, MessageEv, PairStatusEv

from agent import process_message


# Load environment variables
load_dotenv()

SESSION_NAME = os.getenv("WHATSAPP_SESSION_NAME", "ecommerce_bot")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create WhatsApp client
client = NewClient(SESSION_NAME)

# Store processed WhatsApp message IDs
processed_messages = set()


@client.event(ConnectedEv)
def on_connected(client: NewClient, event: ConnectedEv):
    """Handle successful WhatsApp connection."""
    logger.info("WhatsApp connected successfully!")


@client.event(PairStatusEv)
def on_pair_status(client: NewClient, event: PairStatusEv):
    """Display the linked WhatsApp account."""
    logger.info(f"WhatsApp account linked: {event.ID.User}")


@client.event(MessageEv)
def on_message(client: NewClient, message: MessageEv):
    """Receive WhatsApp messages and forward them to the AI agent."""

    try:
        # Extract incoming text
        user_message = extract_text(message.Message)

        if not user_message:
            return

        # Get message source
        source = message.Info.MessageSource

        # Ignore messages sent by the bot itself
        if source.IsFromMe:
            return

        # Prevent duplicate message processing
        message_id = message.Info.ID

        if message_id in processed_messages:
            logger.info(f"Duplicate message ignored: {message_id}")
            return

        processed_messages.add(message_id)

        # Get customer's WhatsApp ID
        customer_name = source.Sender.User

        if not customer_name:
            customer_name = source.Chat.User

        chat = source.Chat

        logger.info(f"Message received from {customer_name}: {user_message}")

        # Process message using the AI agent
        response = process_message(user_message, customer_name)

        # Send AI response back to WhatsApp
        client.send_message(chat, response)

        logger.info(f"Response sent to {customer_name}")

    except Exception:
        logger.exception("Error processing WhatsApp message")

        try:
            client.send_message(
                message.Info.MessageSource.Chat,
                "Sorry, something went wrong. Please try again."
            )
        except Exception:
            logger.exception("Could not send error message")


if __name__ == "__main__":
    logger.info("Starting E-Commerce WhatsApp AI Agent...")
    client.connect()