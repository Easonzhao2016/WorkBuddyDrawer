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
if port:
    app.run(port=int(port))
else:
    print("端口未指定，将以8000端口启动！")
    app.run(port=8000)