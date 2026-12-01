from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
import subprocess

HOST = "radxa@100.97.155.75"
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
       "-o", "StrictHostKeyChecking=accept-new", "-o", "UserKnownHostsFile=NUL",
       "-o", "UpdateHostKeys=no", HOST]
SOUNDS = {"quack": "嘎嘎叫", "laugh": "笑声", "curious": "好奇", "excited": "兴奋",
          "yes": "肯定", "no_a": "拒绝", "sad": "难过", "impatient": "不耐烦"}
playback_lock = Lock()

def play(name):
    if name == "quack":
        subprocess.run(SSH + ["timeout 5 robotctl quack"], check=True, timeout=15)
        return
    command = f'aplay -q -D plughw:CARD=aic3104,DEV=0 "$HOME/.local/share/microduck-sounds/{name}.wav"'
    subprocess.run(SSH + [command], check=True, timeout=12)

class Page(BaseHTTPRequestHandler):
    def reply(self, code, body, content_type="text/plain"):
        self.send_response(code)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_GET(self):
        if self.path != "/":
            self.reply(404, "")
            return
        buttons = "".join(f'<button data-sound="{name}">{label}</button>'
                          for name, label in SOUNDS.items())
        self.reply(200, """<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Microduck 音效</title><style>
body{font:16px system-ui;background:#f5f6f7;color:#172024;margin:0}
main{max-width:580px;margin:10vh auto;padding:24px}
section{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
button{font:inherit;padding:16px;background:white;border:1px solid #cbd3d6;border-radius:10px;cursor:pointer}
button:hover{background:#e9f7f4}button:disabled{opacity:.55}
</style><main><h1>Microduck 音效</h1><section>""" + buttons + """</section>
<p id="status" role="status"></p></main><script>
const buttons = [...document.querySelectorAll('button')];
const statusLine = document.querySelector('#status');
for (const button of buttons) button.onclick = async () => {
  buttons.forEach(b => b.disabled = true);
  statusLine.textContent = '正在请求播放 ' + button.textContent;
  try {
    const response = await fetch('/play/' + button.dataset.sound, {method:'POST'});
    statusLine.textContent = await response.text();
  } catch {
    statusLine.textContent = '试音页连接中断';
  } finally {
    buttons.forEach(b => b.disabled = false);
  }
};
</script></html>""", "text/html")

    def do_POST(self):
        name = self.path.removeprefix("/play/")
        if self.headers.get("Origin") != "http://127.0.0.1:8091" or name not in SOUNDS:
            self.reply(403, "")
            return
        if not playback_lock.acquire(blocking=False):
            self.reply(409, "正在播放，请稍后重试")
            return
        try:
            play(name)
        except (subprocess.SubprocessError, OSError, ValueError):
            self.reply(502, "播放失败，请检查主控连接后重试")
            return
        finally:
            playback_lock.release()
        self.reply(200, "已发送到鸭子喇叭：" + SOUNDS[name])

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8091), Page).serve_forever()
