import threading
import socket
import argparse
import os

class Server(threading.Thread):
    def __init__(self, host, port):
        super().__init__()
        self.connections = []
        self.host = host
        self.port = port
    
    def run(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((self.host, self.port))
        sock.listen(1)
        print(f"Listening on {sock.getsockname()}")
        
        while True:
            sc, sockname = sock.accept()
            print(f"Accepted connection from {sc.getpeername()} to {sc.getsockname()}")
            server_socket = ServerScoket(sc, sockname, self)
            server_socket.start()
            self.connections.append(server_socket)
            print("Ready to recieve messages from ", sc.getpeername())
    
    def broadcast(self, message, source):
        for conn in self.connections:
            if conn.sockname != source:
                conn.send(message)
    
    def remove_connection(self, connection):
        self.connections.remove(connection)
        
        
class ServerScoket(threading.Thread):
    def __init__(self, sc, sockname, server):
        super().__init__()
        self.sc = sc
        self.sockname = sockname
        self.server = server
    
    def run(self):
        while True:
            message = self.sc.recv(1024).decode('ascii')
            if message:
                print(f"{self.sockname} says {message}")
                self.server.broadcast(message, self.sockname)
            else:
                print(f"Closing connection to {self.sockname}")
                self.sc.close()
                self.server.remove_connection(self)
                return
    def send(self, message):
        self.sc.sendall(message.encode('ascii'))
    
def exit(server):
    while True:
        ipt= input("")
        if ipt == "q":
            print("Closing all connections...")
            for conn in server.connections:
                conn.sc.close()
            print("Server shut down.")
            os._exit(0)
            
            
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chatroom Server")
    parser.add_argument("--host", type=str, default="localhost", help="Host to bind the server")
    parser.add_argument("--port", type=int, default=1060, help="Port to bind the server")
    args = parser.parse_args()
    server = Server(args.host, args.port)
    server.start()
    exit_thread = threading.Thread(target=exit, args=(server,))
    exit_thread.start()
    