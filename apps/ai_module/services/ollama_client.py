import requests


class OllamaClient:
    def __init__(self, model="gemma3:4b", base_url="http://localhost:11434"):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate_response(self, messages):
        """
        Надсилає повідомлення до Ollama
        та повертає відповідь мовної моделі.
        """

        url = f"{self.base_url}/api/chat"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": 0.7},
        }

        try:
            response = requests.post(url, json=payload, timeout=180)

            response.raise_for_status()

            result = response.json()

            return result["message"]["content"].strip()

        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Не вдалося підключитися до Ollama. " "Переконайся, що Ollama запущена."
            )

        except requests.exceptions.Timeout:
            raise RuntimeError("Час очікування відповіді від Ollama вичерпано.")

        except requests.exceptions.HTTPError as error:
            raise RuntimeError(f"Помилка Ollama API: {error}")

        except (KeyError, ValueError):
            raise RuntimeError("Ollama повернула некоректну відповідь.")
