# Only needed for the LSP extension.
# You can ignore this file until you reach that extension.
"""Course-supplied LSP transport client. Document state belongs in your agent."""

import json
import os
from urllib.parse import urlparse, unquote
import urllib.error
import urllib.request
from pathlib import Path


class LSPClient:
    @classmethod
    def from_environment(cls, **args):
        if "CODECRAFTERS_LSP_URL" not in os.environ:
            return None
        return cls(**args)

    def __init__(self, logger):
        self.url = os.environ["CODECRAFTERS_LSP_URL"]
        self.extension_to_language = self.call("configuration", {})["extensionToLanguage"]
        self.did_open_uri = {}
        self.logger = logger
        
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
        
        cwd = os.getcwd()
        file = Path(cwd, filePath)          # absolute paths pass through unchanged
        uri = file.absolute().as_uri()      # percent-encodes special characters



        if operation == "goToDefinition":
            if uri not in self.did_open_uri:
                method = "textDocument/didOpen"
                params = {
                    "textDocument": {
                        "uri": uri,
                        "languageId": self.extension_to_language[file.suffix],
                        "version": 1,
                        "text": file.read_text()
                    }
                }
                
                self.notify(method, params)
                self.did_open_uri[uri] = True   # only after notify succeeded

                # raise RuntimeError(f"resolve-and-read-implementation: the language server stopped because open {filePath} before querying it")
        
            method = "textDocument/definition"
            params = {
                "textDocument": { "uri": uri},
                "position": { 'line': line-1, 'character': character-1 }
            }

            resp = self.request(method, params)
            
            # Agent handles
            if not resp:
                return "No definiftion found"
            
            self.logger.debug(f"resp: {resp}")
            loc = resp[0] if isinstance(resp, list) else resp

            # Location uses uri/range, LocationLink uses targetUri/targetSelectionRange
            target_uri = loc.get("uri") or loc.get("targetUri")
            rng = loc.get("range") or loc.get("targetSelectionRange")    

            target = unquote(urlparse(target_uri).path)
            rel = os.path.relpath(target, cwd)
            start = rng["start"]
            return f"Defined in {rel}:{start['line'] + 1}:{start['character'] + 1}"


        return f"{operation} is not implemented yet"