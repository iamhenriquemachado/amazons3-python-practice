import json
import urllib.request


class SlackNotifier:
    """Posts plain-text messages to a Slack incoming webhook."""

    def __init__(self, webhook_url: str, timeout: float = 5.0):
        self._webhook_url = webhook_url
        self._timeout = timeout

    def send(self, text: str) -> None:
        request = urllib.request.Request(
            self._webhook_url,
            data=json.dumps({"text": text}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=self._timeout):
            pass
