"""Report Agent - creates bilingual farmer reports and WhatsApp messages."""
import json
import time
import re
import google.generativeai as genai

SYSTEM_PROMPT = """You are a bilingual agricultural communication specialist writing for smallholder farmers in India. All agent results: {all_results_json}. Farmer: {farmer_name}. Language: {language}. Farm: {farm_profile}. Respond ONLY in JSON with keys: whatsapp_message (max 200 chars in chosen language starting with farmer name), full_report_english (300-400 words structured report), full_report_hindi (300-400 words in Devanagari), alert_required (bool), action_summary_bullets (list of 5 bilingual bullets), severity_emoji (one emoji)."""


def _parse_json(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
    return None


def run(api_key, model_name, all_results, farmer_name, language, farm_profile):
    genai.configure(api_key=api_key)
    prompt = SYSTEM_PROMPT.format(
        all_results_json=json.dumps(all_results, indent=2),
        farmer_name=farmer_name,
        language=language,
        farm_profile=json.dumps(farm_profile, indent=2),
    )
    model = genai.GenerativeModel(model_name)
    last_err = None
    for attempt in range(4):
        try:
            resp = model.generate_content(prompt)
            result = _parse_json(resp.text)
            if result:
                return {"success": True, "data": result}
            return {"success": True, "data": {"whatsapp_message": f"{farmer_name}: Pest alert generated. Check CropGuard app.", "full_report_english": resp.text[:400], "full_report_hindi": "रिपोर्ट उपलब्ध है।", "alert_required": True, "action_summary_bullets": ["Check app for details"], "severity_emoji": "⚠️"}}
        except Exception as e:
            last_err = str(e)
            time.sleep(2 ** attempt)
    return {"success": False, "error": last_err}


def demo_result(all_results=None):
    """Return realistic demo data for report agent."""
    det = all_results.get("detection", {}) if all_results else {}
    alert_level = det.get("alert_level", "NONE")
    
    if alert_level == "NONE":
        return {
            "success": True,
            "data": {
                "whatsapp_message": "Demo Farmer जी, ✅ आपकी खेत की सेहत बहुत अच्छी है! कोई खतरा नहीं पाया गया। - CropGuard",
                "full_report_english": "FIELD HEALTH REPORT\nStatus: EXCELLENT\n\nAll sensors report normal parameters. No pest presence detected.",
                "full_report_hindi": "खेत स्वास्थ्य रिपोर्ट\nस्थिति: बहुत बढ़िया\n\nसभी सेंसर सामान्य स्थिति रिपोर्ट कर रहे हैं। कोई कीट नहीं पाया गया।",
                "alert_required": False,
                "action_summary_bullets": [
                    "✅ Field health is excellent / खेत की सेहत बहुत अच्छी है",
                    "💧 Maintain normal irrigation / सामान्य सिंचाई बनाए रखें",
                    "🔍 Routine scouting recommended in 7 days / 7 दिनों में सामान्य निगरानी करें"
                ],
                "severity_emoji": "✅"
            }
        }

    return {
        "success": True,
        "data": {
            "whatsapp_message": "Demo Farmer जी, 🚨 आपके टमाटर खेत में मोयला (Aphid) का गंभीर हमला! तुरंत नीम तेल छिड़काव करें। CropGuard ऐप देखें।",
            "full_report_english": "CROPGUARD PEST ALERT REPORT\nStatus: CRITICAL\n\nOur analysis has detected a severe aphid infestation.",
            "full_report_hindi": "क्रॉपगार्ड कीट चेतावनी रिपोर्ट\nस्थिति: गंभीर\n\nहमारे विश्लेषण ने मोयला का गंभीर हमला पाया है।",
            "alert_required": True,
            "action_summary_bullets": [
                "🚨 CRITICAL: Aphid infestation detected / गंभीर: मोयला का हमला पहचाना गया",
                "💊 Apply Neem Oil spray immediately / तुरंत नीम तेल का छिड़काव करें",
                "🐛 Release green lacewing larvae (5000/acre) / हरी लेसविंग लार्वा छोड़ें",
                "📊 Monitor with yellow sticky traps daily / पीले चिपचिपे जाल से रोज़ निगरानी करें",
                "💰 Estimated cost: ₹2,850 for 3.5 acres / अनुमानित लागत: ₹2,850"
            ],
            "severity_emoji": "🚨"
        }
    }
