"""
DataSaathi — Twilio WhatsApp Integration
Sends business summary alerts via WhatsApp using Twilio sandbox.
"""

from twilio.rest import Client


def send_whatsapp_summary(to_number, message, account_sid, auth_token, from_number="whatsapp:+14155238886"):
    """
    Send a WhatsApp message via Twilio.
    
    Args:
        to_number: Recipient's WhatsApp number (e.g., '+919876543210')
        message: The message text to send
        account_sid: Twilio Account SID
        auth_token: Twilio Auth Token
        from_number: Twilio WhatsApp sandbox number (default: Twilio sandbox)
    
    Returns:
        dict with status and message SID or error details
    """
    try:
        # Ensure proper WhatsApp format
        if not to_number.startswith("whatsapp:"):
            to_number = f"whatsapp:{to_number}"
        if not from_number.startswith("whatsapp:"):
            from_number = f"whatsapp:{from_number}"

        client = Client(account_sid, auth_token)

        twilio_message = client.messages.create(
            body=message,
            from_=from_number,
            to=to_number
        )

        return {
            "success": True,
            "message_sid": twilio_message.sid,
            "status": twilio_message.status
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def format_summary_message(top_product, revenue_today, alert_text):
    """
    Format the WhatsApp summary message.
    
    Args:
        top_product: Name of the top selling product
        revenue_today: Total revenue figure
        alert_text: Alert or key insight text
    
    Returns:
        Formatted message string
    """
    message = (
        f"📊 *DataSaathi Daily Report*\n\n"
        f"• *Top Product:* {top_product}\n"
        f"• *Revenue Today:* ₹{revenue_today:,.2f}\n"
        f"• *Alert:* {alert_text}\n\n"
        f"_Powered by DataSaathi — AI for Indian SMBs_"
    )
    return message
