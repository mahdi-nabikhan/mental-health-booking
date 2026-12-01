import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def send_pattern_sms(
    phone_number: str,
    template: str,
    date_str: str,
    time_str: str,
) -> None:
    api_key = settings.SMS_API_KEY
    provider = settings.SMS_PROVIDER.lower()

    if not api_key:
        logger.warning("SMS_API_KEY is not set. Skipping SMS to %s", phone_number)
        return

    if provider == "kavenegar":
        _send_kavenegar(api_key, phone_number, template, date_str, time_str)
    elif provider == "smsir":
        _send_smsir(api_key, phone_number, template, date_str, time_str)
    else:
        raise ValueError(f"Unsupported SMS provider: {provider}")


def _send_kavenegar(
    api_key: str,
    receptor: str,
    template: str,
    date_str: str,
    time_str: str,
) -> None:
    """
    الگو در پنل کاوه‌نگار:
    نوبت شما برای تاریخ %token ساعت %token2 ثبت شد.
    نکته: توکن‌های کاوه‌نگار نباید فاصله (space) داشته باشند.
    """
    url = f"https://api.kavenegar.com/v1/{api_key}/verify/lookup.json"
    payload = {
        "receptor": receptor,
        "template": template,
        "token": date_str,
        "token2": time_str,
    }
    response = requests.post(url, data=payload, timeout=10)
    response.raise_for_status()


def _send_smsir(
    api_key: str,
    mobile: str,
    template_id: str,
    date_str: str,
    time_str: str,
) -> None:

    url = "https://api.sms.ir/v1/send/verify"
    headers = {
        "X-API-KEY": api_key,
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    payload = {
        "mobile": mobile,
        "templateId": int(template_id),
        "parameters": [
            {"name": "DATE", "value": date_str},
            {"name": "TIME", "value": time_str},
        ],
    }
    response = requests.post(url, json=payload, headers=headers, timeout=10)
    response.raise_for_status()