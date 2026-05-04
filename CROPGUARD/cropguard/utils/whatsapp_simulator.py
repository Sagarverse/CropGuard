"""WhatsApp alert simulator - stores messages in database for SaaS persistence."""
import uuid
from datetime import datetime
import streamlit as st


def send_alert(recipient_phone, message_text, farmer_name="Farmer", pdf_path=None):
    """Send an alert and store it in the database log."""
    import database
    
    # Try to find farmer_id from session state first
    farmer_id = None
    try:
        farmer_id = st.session_state.get("active_farmer_id")
    except Exception:
        pass
        
    # If called from background thread, we need to find the farmer_id by phone
    if not farmer_id:
        farmers = database.get_farmers()
        target = next((f for f in farmers if f["phone"] == recipient_phone), None)
        if target:
            farmer_id = target["id"]
            
    if farmer_id:
        # Save to DB for persistence across sessions/threads
        database.save_message(farmer_id, message_text, sender="CropGuard", pdf_path=pdf_path)
    
    # Try real Twilio sending
    twilio_sid = database.get_setting("twilio_sid")
    twilio_token = database.get_setting("twilio_token")
    twilio_from = database.get_setting("twilio_from")
    
    if twilio_sid and twilio_token and twilio_from:
        try:
            from twilio.rest import Client
            client = Client(twilio_sid, twilio_token)
            
            # Format phone number for WhatsApp
            to_phone = recipient_phone if recipient_phone.startswith("whatsapp:") else f"whatsapp:{recipient_phone}"
            from_phone = twilio_from if twilio_from.startswith("whatsapp:") else f"whatsapp:{twilio_from}"
            
            # Send message using Twilio WhatsApp Content Template
            message = client.messages.create(
                from_=from_phone,
                content_sid='HXb5b62575e6e4ff6129ad7c8efe1f983e',
                content_variables='{"1":"12/1","2":"3pm"}',
                to=to_phone
            )
            print(f"Twilio WhatsApp sent successfully! SID: {message.sid}")
        except Exception as e:
            print(f"Twilio sending failed: {e}")
            
    return True


def get_log():
    """Return the WhatsApp message log for active farmer from database."""
    import database
    try:
        farmer_id = st.session_state.get("active_farmer_id")
    except Exception:
        return []
        
    if not farmer_id: return []
    
    messages = database.get_messages(farmer_id)
    # Convert DB format to simulator entry format for UI rendering
    log = []
    for m in messages:
        # Parse timestamp to just time if it's long
        ts = m["timestamp"]
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(ts)
            ts = dt.strftime("%H:%M")
        except:
            pass
            
        log.append({
            "timestamp": ts,
            "sender": m["sender"],
            "message_text": m["message"],
            "farmer_name": "Farmer", # placeholder
            "recipient_phone": "",
            "pdf_path": m.get("pdf_path"),
            "status": "delivered"
        })
    return log


def clear_log():
    """Clear the WhatsApp message log for active farmer in database."""
    import database
    farmer_id = st.session_state.get("active_farmer_id")
    if farmer_id:
        database.clear_messages(farmer_id)


def render_chat_bubble(entry):
    """Render a WhatsApp-style chat bubble using custom HTML."""
    status_text = entry.get('status', 'delivered')
    status_color = "#34B7F1"
    
    attachment_html = ""
    pdf_path = entry.get("pdf_path")
    if pdf_path:
        import base64
        import os
        try:
            if os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    b64 = base64.b64encode(f.read()).decode()
                filename = os.path.basename(pdf_path)
                attachment_html = f"""
                <div style="background:#075E5415;border:1px solid #075E5430;border-radius:8px;padding:8px;margin-top:8px;margin-bottom:8px;display:flex;align-items:center;gap:8px;">
                    <div style="font-size:24px;">📄</div>
                    <div style="flex-grow:1;">
                        <div style="font-size:12px;font-weight:600;color:#075E54;">{filename}</div>
                        <div style="font-size:10px;color:#666;">PDF Document</div>
                    </div>
                    <a href="data:application/pdf;base64,{b64}" download="{filename}" style="background:#075E54;color:white;text-decoration:none;padding:4px 8px;border-radius:4px;font-size:11px;font-weight:bold;">Download</a>
                </div>
                """
        except Exception:
            pass
            
    msg_html = entry['message_text'].replace("\n", "<br>")
    
    html = f'<div style="display:flex;justify-content:flex-end;margin-bottom:12px;">'
    html += f'<div style="background:#DCF8C6;border-radius:12px 12px 0 12px;padding:12px 16px;max-width:75%;box-shadow:0 1px 2px rgba(0,0,0,0.1);font-family:\'Segoe UI\',sans-serif;">'
    html += f'<div style="font-weight:600;font-size:13px;color:#075E54;margin-bottom:4px;">📱 CropGuard Alert</div>'
    html += f'<div style="font-size:14px;color:#303030;line-height:1.5;margin-bottom:6px;">{msg_html}</div>'
    if attachment_html:
        html += attachment_html
    html += f'<div style="display:flex;justify-content:flex-end;align-items:center;gap:6px;">'
    html += f'<span style="font-size:11px;color:#999;">{entry["timestamp"]}</span>'
    html += f'<span style="color:{status_color};font-size:11px;font-style:italic;">{status_text}</span>'
    html += f'</div></div></div>'
    
    return html

