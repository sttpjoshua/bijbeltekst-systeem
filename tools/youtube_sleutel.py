"""Eenmalig op je eigen computer: maakt de YouTube-sleutel (refresh token) voor YouTube Shorts.

Gebruik:  python3 tools/youtube_sleutel.py CLIENT_ID CLIENT_SECRET
(CLIENT_ID en CLIENT_SECRET komen uit Google Cloud Console > APIs en services > Inloggegevens > OAuth-client, type 'Desktop-app'.)

Je browser opent; log in met het Google-account van het YouTube-kanaal Bibleverse en geef toestemming.
Daarna staan hier de drie geheimen die je in GitHub zet (Settings > Secrets and variables > Actions):
YT_CLIENT_ID, YT_CLIENT_SECRET en YT_REFRESH_TOKEN. Alleen standaard-Python, niets te installeren.
"""
import http.server, json, sys, urllib.parse, urllib.request, webbrowser

if len(sys.argv) != 3:
    sys.exit(__doc__)
cid, geheim = sys.argv[1].strip(), sys.argv[2].strip()
POORT = 8765
TERUG = f"http://127.0.0.1:{POORT}/"
code = {}

class Ontvanger(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        code["c"] = (q.get("code") or [None])[0]
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
        self.wfile.write("Gelukt. Je kunt dit venster sluiten en teruggaan naar het terminalvenster.".encode())
    def log_message(self, *a):
        pass

url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
    "client_id": cid, "redirect_uri": TERUG, "response_type": "code", "access_type": "offline", "prompt": "consent",
    "scope": "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"})
print("Je browser opent nu. Lukt dat niet, open dan deze link:\n" + url)
webbrowser.open(url)
http.server.HTTPServer(("127.0.0.1", POORT), Ontvanger).handle_request()
if not code.get("c"):
    sys.exit("Geen toestemming ontvangen. Probeer het opnieuw.")
data = urllib.parse.urlencode({"code": code["c"], "client_id": cid, "client_secret": geheim,
                               "redirect_uri": TERUG, "grant_type": "authorization_code"}).encode()
antwoord = json.load(urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=data)))
if "refresh_token" not in antwoord:
    sys.exit(f"Geen refresh token ontvangen: {antwoord}")
print("\nZet deze drie geheimen in GitHub (Settings > Secrets and variables > Actions > New repository secret):\n")
print("YT_CLIENT_ID      =", cid)
print("YT_CLIENT_SECRET  =", geheim)
print("YT_REFRESH_TOKEN  =", antwoord["refresh_token"])
print("\nZet daarna in het dashboard bij Bediening > Platformen YouTube aan.")
