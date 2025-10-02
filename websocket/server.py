#!/usr/bin/env python3
import asyncio
import random
import tornado.ioloop
import tornado.web
import tornado.websocket

clients = set()
FRUITS = ["apple", "banana", "cherry", "durian", "grape", "kiwi", "mango", "orange", "pear", "plum"]

class WSHandler(tornado.websocket.WebSocketHandler):
    def open(self):
        clients.add(self)

    def on_close(self):
        clients.discard(self)

class Main(tornado.web.RequestHandler):
    def get(self):
        self.write("WebSocket at /ws")

def make_app():
    return tornado.web.Application([
        (r"/", Main),
        (r"/ws", WSHandler),
    ])

async def producer():
    while True:
        await asyncio.sleep(3)
        fruit = random.choice(FRUITS)
        for c in list(clients):
            try:
                c.write_message(fruit)
            except Exception:
                clients.discard(c)

if __name__ == "__main__":
    app = make_app()
    app.listen(8888)
    loop = tornado.ioloop.IOLoop.current()
    asyncio.get_event_loop().create_task(producer())
    print("WebSocket server on ws://127.0.0.1:8888/ws")
    loop.start()
