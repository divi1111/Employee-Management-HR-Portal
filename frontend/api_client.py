import os
import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

class APIError(Exception):
    pass

class APIClient:
    def __init__(self, token=None):
        self.token = token

    def request(self, method, path, **kwargs):
        headers = kwargs.pop("headers", {})
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            response = requests.request(method, f"{API_BASE_URL}{path}",
                                        headers=headers, timeout=8, **kwargs)
        except requests.RequestException as exc:
            raise APIError("Cannot connect to the API. Make sure FastAPI is running.") from exc
        if not response.ok:
            try:
                detail = response.json().get("detail", "Request failed")
            except ValueError:
                detail = "Request failed"
            raise APIError(detail if isinstance(detail, str) else str(detail))
        return response.json() if response.content else {}

    def get(self, path, **kwargs): return self.request("GET", path, **kwargs)
    def post(self, path, **kwargs): return self.request("POST", path, **kwargs)
    def put(self, path, **kwargs): return self.request("PUT", path, **kwargs)
    def patch(self, path, **kwargs): return self.request("PATCH", path, **kwargs)
    def delete(self, path, **kwargs): return self.request("DELETE", path, **kwargs)
