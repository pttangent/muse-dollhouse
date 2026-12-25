"""Opens the doll house. A page may not read its own model straight from the disk, so this serves the folder to this computer only."""
import functools,http.server,mimetypes,os,socketserver,threading,webbrowser
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),"web"));mimetypes.add_type("text/javascript",".js");mimetypes.add_type("application/wasm",".wasm");mimetypes.add_type("image/webp",".webp")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
class S(socketserver.ThreadingMixIn,http.server.HTTPServer):daemon_threads=True
s=S(("127.0.0.1",0),H);u="http://127.0.0.1:%d/"%s.server_port;print("Doll house:",u,"  (Ctrl+C to stop)",flush=True)
if not os.environ.get("NO_BROWSER"):threading.Timer(.4,webbrowser.open,[u]).start()
try:s.serve_forever()
except KeyboardInterrupt:pass
