# Imperial OSINT Tools — módulo migrado
# Distribuído sob GPL-3.0. Créditos upstream em CREDITS.md.

from imperial.tools.util import *
from imperial.tools.config import *
try:
    import requests
except Exception as e:
   ErrorModule(e)
   

Title("Discord Webhook Delete")

try:
    webhook_url = input(f"\n{BEFORE + current_time_hour() + AFTER} {INPUT} URL Webhook -> {color.RESET}")
    if CheckWebhook(webhook_url) == False:
        ErrorWebhook()
    try:
        response = requests.delete(webhook_url)
        response.raise_for_status()
        print(f"{BEFORE + current_time_hour() + AFTER} {INFO} Webhook Deleted.")
        Continue()
        Reset()
    except:
        ErrorWebhook()
except Exception as e:
    Error(e)