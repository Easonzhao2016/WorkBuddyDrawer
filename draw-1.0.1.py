from flask import *
from PIL import Image
import sys
import os
import threading
try:
    port = sys.argv[1]
except IndexError:
    port = None
app = Flask(__name__)
images = {
    "loaded_images":{}
}
def update_img(id,x,y,r,g,b,auto = False):
    try:
        images["loaded_images"][id][x, y] = (r, g, b)
    except IndexError:
        if not auto:
            return "坐标越界！",400
    return "完成"
def batch_update_img(list):
    for i in list:
        update_img(i["id"],i["x"]-1,i["y"]-1,i["r"],i["g"],i["b"],True)
@app.route('/favicon.ico')
def favicon():
    return "",204
@app.route("/new")
def new():
    global images
    x = int(request.args['x'])
    y = int(request.args['y'])
    id = request.args['id']
    if id in images["loaded_images"].keys():
        return "id已存在！",400
    images[id] = Image.new("RGB", (x, y), (255, 255, 255))
    images["loaded_images"][id] = images[id].load()
    return "完成"
@app.route("/draw")
def draw():
    global images
    id = request.args['id']
    x = int(request.args['x'])-1
    y = int(request.args['y'])-1
    r = int(request.args['r'])
    g = int(request.args['g'])
    b = int(request.args['b'])
    if not id in images["loaded_images"].keys():
        return "id不存在！",400
    return update_img(id,x,y,r,g,b)
@app.route("/")
def home():
    return """
    <port>表示端口，实际使用时替换为真实端口即可。

    /draw
    请求方式：GET
    请求地址：http://127.0.0.1:<port>/draw
    参数：id（字符串）、x（整数，1~宽度）、y（整数，1~高度）、r、g、b（整数，0~255）

    /batch_draw
    请求方式：POST
    请求地址：http://127.0.0.1:<port>/batch_draw
    请求头：Content-Type: application/json
    请求体：JSON，包含 id（字符串）和 arg（数组，每项含 id、x、y、r、g、b，坐标 0-based）

    /save
    请求方式：GET
    请求地址：http://127.0.0.1:<port>/save
    参数：id（字符串）、path（字符串，保存路径）

    /delete
    请求方式：GET
    请求地址：http://127.0.0.1:<port>/delete
    参数：id（字符串）

    /exit
    请求方式：GET
    请求地址：http://127.0.0.1:<port>/exit
    参数：无

    /ping
    请求方式：GET
    请求地址：http://127.0.0.1:<port>/ping
    参数：无
    """
@app.route("/delete")
def delete():
    global images
    id = request.args['id']
    if not id in images["loaded_images"].keys():
        return "id不存在！",400
    del images["loaded_images"][id]
    del images[id]
    return "完成"
@app.route("/save")
def save():
    path = request.args["path"]
    id = request.args['id']
    if not id in images["loaded_images"].keys():
        return "id不存在！",400
    images[id].save(path)
    return "完成"
@app.route("/batch_draw", methods=["POST"])
def batch_draw():
    args = request.json
    id = args["id"]
    threading.Thread(target=batch_update_img,args = (args["arg"],),daemon=True).start()
    return "任务运行中！",202
@app.route("/exit")
def exit():
    threading.Timer(1.0, lambda:os._exit(0)).start()
    return "完成，程序将在1秒后退出"
@app.route("/ping")
def ping():
    return "链接成功"
@app.errorhandler(404)
def api_info(_):
    return redirect("/")
if port:
    app.run(port=int(port))
else:
    print("端口未指定，将以8000端口启动！")
    app.run(port=8000)