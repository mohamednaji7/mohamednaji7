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
    
    def _operation_payload(self, operation, uri, line, character):
        method, params = None, None        
        if operation == "goToDefinition":
            method = "textDocument/definition"
            params = {
                "textDocument": { "uri": uri},
                "position": { 'line': line, 'character': character }
            }
        elif operation == "findReferences":
            method = "textDocument/references"
            params = {
                "textDocument": { "uri": uri},
                "position": { 'line': line, 'character': character},
                'context': {"includeDeclaration": True},
            }
        return (method, params)
    
    def _notify_payload(self, uri):
        file = unquote(urlparse(uri).path)
        file = Path(file)
        method = "textDocument/didOpen"
        params = {
            "textDocument": {
                "uri": uri,
                "languageId": self.extension_to_language[file.suffix],
                "version": 1,
                "text": file.read_text()
            }
        }
        return (method, params)

    def _loc_parsing(self, loc):
        # Location uses uri/range, LocationLink uses targetUri/targetSelectionRange
        # target_uri = loc.get("uri") or loc.get("targetUri")
        # rng = loc.get("range") or loc.get("targetSelectionRange") 
        uri = loc["uri"]
        rng = loc["range"] 
        cwd = os.getcwd()

        target = unquote(urlparse(uri).path)
        rel = os.path.relpath(target, cwd)
        start = rng["start"]
        return (rel, f"{start['line'] + 1}:{start['character'] + 1}")

    
    def agent_call(self, operation, filePath, line, character):
        
        imp_ops = ["goToDefinition",  'findReferences']
        if operation not in imp_ops:
            return f"{operation} is not implemented yet"

        cwd = os.getcwd()
        file = Path(cwd, filePath)          # absolute paths pass through unchanged
        uri = file.absolute().as_uri()      # percent-encodes special characters
        
        method, params = self._operation_payload(operation, uri, line-1, character-1)


        if method and params:
            if uri not in self.did_open_uri:
                payload = self._notify_payload(uri)
                self.notify( payload[0], payload[1] )
                self.did_open_uri[uri] = True   # only after notify succeeded

            resp = self.request(method, params)
            
            
            self.logger.debug(f"resp: {resp}")
        
        # Agent handles
        output = ""
        if operation == 'goToDefinition':
            if not resp:
                output = "No definiftion found"
            else:
                loc = resp[0] if os.getenv('LOCAL_TEST')=='true' else resp

                rel, line_pos = self._loc_parsing(loc)
                output = f"Defined in {rel}:{line_pos}"
        elif operation == 'findReferences':
            if not resp:
                output = "No references found."
            else: 
                rel_lines = {}
                for loc in resp:
                    rel, line_pos = self._loc_parsing(loc)
                    rel_lines.setdefault(rel, set()).add(line_pos)
                num_ref = 0
                for rel, lines in rel_lines.items():
                    output += f"\n{rel}:\n"
                    for line in lines:
                        num_ref += 1
                        output += f"  Line {line}\n"
                output = f"Found {num_ref} references across {len(rel_lines)} files:\n{output}"

        return output