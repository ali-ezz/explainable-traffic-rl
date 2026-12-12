"""Take a screenshot of the dashboard with headless Chrome (used for the README figures).
   python gui/screenshot.py "<url with deep-link parameters>" out.png [wait_seconds] [width] [height]
The server (python gui/server.py) must already be running."""
import asyncio, json, os, shutil, subprocess, sys, tempfile, time, base64, urllib.request, websockets

# set CHROME_PATH to your Chrome/Chromium executable if it is not in the macOS default location
CHROME = os.environ.get("CHROME_PATH", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
PROFILE = os.path.join(tempfile.gettempdir(), "chrome_shot")


async def shot(url, out, wait, w, h):
    shutil.rmtree(PROFILE, ignore_errors=True)       # fresh profile: no cached files
    proc = subprocess.Popen([CHROME, "--headless=new", "--remote-debugging-port=9333", "--disable-gpu",
                             f"--window-size={w},{h}", f"--user-data-dir={PROFILE}", "about:blank"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen("http://localhost:9333/json"))
                break
            except Exception:
                time.sleep(0.2)
        ws_url = [t for t in tabs if t["type"] == "page"][0]["webSocketDebuggerUrl"]
        async with websockets.connect(ws_url, max_size=50_000_000) as ws:
            n = 0
            async def call(method, **params):
                nonlocal n
                n += 1
                await ws.send(json.dumps(dict(id=n, method=method, params=params)))
                while True:
                    r = json.loads(await ws.recv())
                    if r.get("id") == n:
                        return r.get("result")
            await call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1.5, mobile=False)
            await call("Page.navigate", url=url)
            await asyncio.sleep(wait)
            r = await call("Page.captureScreenshot", format="png", captureBeyondViewport=False)
            open(out, "wb").write(base64.b64decode(r["data"]))
    finally:
        proc.terminate()


if __name__ == "__main__":
    a = sys.argv
    asyncio.run(shot(a[1], a[2], float(a[3]) if len(a) > 3 else 15, int(a[4]) if len(a) > 4 else 1500, int(a[5]) if len(a) > 5 else 1000))
