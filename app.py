import os
import re
import tempfile
import shutil
from urllib.parse import urlparse

from flask import Flask, request, jsonify, send_file, render_template_string
import yt_dlp

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>视频下载器</title><style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;background:#10131b;color:#f4f6fb;font-family:system-ui,-apple-system,sans-serif;display:grid;place-items:center;padding:22px}
main{width:min(100%,520px);background:#1b2130;border:1px solid #30394d;border-radius:20px;padding:26px;box-shadow:0 18px 60px #0005}
h1{font-size:27px;margin:0 0 8px}p{color:#aeb8ca;line-height:1.6}.hint{font-size:13px}
input{width:100%;padding:16px;border-radius:12px;border:1px solid #45516a;background:#111725;color:white;font-size:16px;margin:12px 0}
button{width:100%;border:0;border-radius:12px;padding:15px;background:#4f7cff;color:white;font-size:16px;font-weight:700}
button:disabled{opacity:.55}#msg{white-space:pre-wrap;margin-top:16px;color:#cbd5e1}
</style></head><body><main><h1>视频下载器</h1><p>粘贴公开视频链接，尝试解析并下载为 MP4。</p>
<form id="f"><input id="url" type="url" placeholder="https://..." required><button id="btn">解析并下载</button></form>
<div id="msg" role="status"></div><p class="hint">仅用于下载你有权保存且平台允许下载的公开视频。无法处理 DRM、付费内容或需要登录/授权的资源。</p></main>
<script>
const f=document.querySelector('#f'),u=document.querySelector('#url'),b=document.querySelector('#btn'),m=document.querySelector('#msg');
f.addEventListener('submit',async e=>{e.preventDefault();b.disabled=true;m.textContent='正在解析，请稍候…';
try{const r=await fetch('/api/download',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u.value.trim()})});
if(!r.ok){let d={};try{d=await r.json()}catch{}throw new Error(d.error||'下载失败，请检查链接或稍后重试。')}
const blob=await r.blob();const cd=r.headers.get('Content-Disposition')||'';const match=cd.match(/filename="?([^";]+)"?/i);const name=match?decodeURIComponent(match[1]):'video.mp4';
const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;document.body.appendChild(a);a.click();a.remove();URL.revokeObjectURL(a.href);m.textContent='下载已开始。';
}catch(err){m.textContent='未能下载：'+err.message;}finally{b.disabled=false;}
});
</script></body></html>"""

@app.get("/")
def index():
    return render_template_string(PAGE)

@app.post("/api/download")
def download():
    data = request.get_json(silent=True) or {}
    url = (data.get("url") or "").strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return jsonify(error="请输入有效的 http 或 https 视频链接。"), 400
    if len(url) > 2000:
        return jsonify(error="链接过长。"), 400

    temp_dir = tempfile.mkdtemp(prefix="video_")
    try:
        options = {
            "outtmpl": os.path.join(temp_dir, "%(title).100B-%(id)s.%(ext)s"),
            "format": "best[ext=mp4]/best",
            "merge_output_format": "mp4",
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
            "max_filesize": 500 * 1024 * 1024,
            "socket_timeout": 20,
            "retries": 2,
        }
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])
        candidates = [os.path.join(temp_dir, n) for n in os.listdir(temp_dir)]
        candidates = [p for p in candidates if os.path.isfile(p) and not p.endswith((".part", ".ytdl"))]
        if not candidates:
            raise RuntimeError("没有找到可下载的视频文件。")
        file_path = max(candidates, key=os.path.getsize)
        response = send_file(file_path, as_attachment=True, download_name=os.path.basename(file_path))
        response.call_on_close(lambda: shutil.rmtree(temp_dir, ignore_errors=True))
        return response
    except Exception as exc:
        shutil.rmtree(temp_dir, ignore_errors=True)
        message = str(exc)
        if len(message) > 240:
            message = message[:240] + "…"
        return jsonify(error=message or "该链接暂不支持。"), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")))
