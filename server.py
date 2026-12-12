import os
import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT_DIR = os.path.realpath(os.getcwd())

class VisualReadingHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        if self.path.split('?')[0].endswith('.json'):
            self.send_header('Cache-Control', 'no-store, must-revalidate')
        super().end_headers()

    def do_POST(self):
        if self.path != '/api/save-story':
            self.send_error(404, 'Not Found')
            return
        try:
            length = int(self.headers.get('Content-Length', 0))
            payload = json.loads(self.rfile.read(length).decode('utf-8'))
            rel_path = payload.get('path', 'stories/adoration.json').lstrip('/')
            story_data = payload.get('data')

            target_path = os.path.realpath(os.path.join(ROOT_DIR, rel_path))
            if not target_path.startswith(ROOT_DIR + os.sep) or not target_path.endswith('.json'):
                self.send_error(403, 'Invalid target path')
                return

            os.makedirs(os.path.dirname(target_path), exist_ok=True)
            with open(target_path, 'w', encoding='utf-8') as f:
                json.dump(story_data, f, ensure_ascii=False, indent=2)

            resp = json.dumps({'ok': True, 'saved': rel_path}).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(resp)))
            self.end_headers()
            self.wfile.write(resp)
            print(f"[SAVED] 已静默更新剧本 -> {rel_path}")
        except Exception as e:
            self.send_error(500, str(e))

if __name__ == '__main__':
    port = 8000
    print(f"🎬 视觉化阅读本地服务已启动: http://localhost:{port}/viewer.html")
    ThreadingHTTPServer(('127.0.0.1', port), VisualReadingHandler).serve_forever()
