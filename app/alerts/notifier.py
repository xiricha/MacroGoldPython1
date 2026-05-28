def build_browser_notification_payload(alert):
    return {
        "title": alert.get("title", "Novo alerta"),
        "body": alert.get("interpretation", ""),
        "level": alert.get("level", "baixo"),
        "timestamp": alert.get("timestamp", "")
    }