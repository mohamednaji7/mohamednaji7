# Only needed for the LSP extension.
# You can ignore this file until you reach that extension.
"""Course-supplied LSP transport client. Document state belongs in your agent."""

import json
import os
import urllib.error
import urllib.request
from pathlib import Path


class LSPClient:
    @classmethod
    def from_environment(cls):
        if "CODECRAFTERS_LSP_URL" not in os.environ:
            return None
        return cls()

    def __init__(self):
        self.url = os.environ["CODECRAFTERS_LSP_URL"]
        self.extension_to_language = self.call("configuration", {})["extensionToLanguage"]
        self.did_open_URI = {}
        
    def call(self, action, payload):
        request = urllib.request.Request(
            self.url + "/" + action,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            raise RuntimeError(error.read().decode("utf-8")) from error

    def request(self, method, params):
        return self.call("request", {"method": method, "params": params})

    def notify(self, method, params):
        return self.call("notify", {"method": method, "params": params})

    def notifications(self, after=0, timeout_ms=0):
        return self.call("notifications", {"after": after, "timeoutMs": timeout_ms})

    def agent_call(self, operation, filePath, line, character):

        proj_path = os.getcwd()
        file = Path(filePath)

        URI = f'file://{proj_path}/{file}'

        if operation == "goToDefinition":
            if URI not in self.did_open_URI:
                method = "textDocument/didOpen"
                params = {
                    "textDocument": {
                        "uri": URI,
                        "languageId": self.extension_to_language[file.suffix],
                        "version": 1,
                        "text": file.read_text()
                    }
                }
                method
                self.notify(method, params)

                # raise RuntimeError(f"resolve-and-read-implementation: the language server stopped because open {filePath} before querying it")
        
            method = "textDocument/definition"
            params = {
                "textDocument": { "uri": URI},
                "position": { 'line': line-1, 'character': character-1 }
            }

            resp = self.request(method, params)
            # print("resp:", resp)

            # Agent handles
            lsp_tool_resp = (
                f"Defined in {Path.from_uri(resp[0]['uri']).relative_to(proj_path)}:"
                f"{resp[0]['range']['start']['line']+1}:"
                f"{resp[0]['range']['start']['character']+1}"
                ""
            )
            self.did_open_URI[URI] = method

            return lsp_tool_resp

        return f"{operation} is not implemented yet"