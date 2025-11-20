import threading
import socket
import argparse
import os
import sys
import tkinter as tk

class Send(threading.Thread):
    def __init__(self, sock, name):
        super().__init__()
        self.sock = sock
        self.name = name
    def run(self):
        while True:
            print('{}: '.format(self.name), end='')
            sys.stdout.flush()
            message = sys.stdin.readline()[:-1]
            if message == "QUIT":
                self.sock.sendall("Server: {} has left the chat.".format(self.name).encode('ascii'))
                break
            else:
                self.sock.sendall("{}: {} ".format(self.name, message).encode('ascii'))
        print("\nQuitting...")
        self.sock.close()
        os.exit(0)

class Receive(threading.Thread):
    def __init__(self, sock, name):
        super().__init__()
        self.sock = sock
        self.name = name
        self.messages = None
    def run(self):
        while True:
            message = self.sock.recv(1024).decode('ascii')
            if message:
                if self.messages:
                    self.messages.insert(tk.END, message)
                    print('hi')
                    print("\r{}\n{}: ".format(message, self.name), end='')
                else:
                    print("\r{}\n{}: ".format(message, self.name), end='')
            else:
                print("\n No. WE have lost connection to the server!")
                print("\n Quitting...")
                self.sock.close()
                os.exit(0)

class Client:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.name = None
        self.messages = None
    
    def start(self):
        print("Trying to connect to {}:{}".format(self.host, self.port))
        self.sock.connect((self.host, self.port))
        print("Connected to {}:{}".format(self.host, self.port))
        print()
        self.name = input("Enter your name: ")
        print()
        print("Welcome, {}! You can start sending messages.".format(self.name))
        send = Send(self.sock, self.name)
        receive = Receive(self.sock, self.name)
        send.start()
        receive.start()
        self.sock.sendall("Server: {} has joined the chat. say whatsup!".format(self.name).encode('ascii'))
        print("\rReady! Leave chat by typing QUIT")
        print("{}: ".format(self.name), end='')
        return receive
    
    def send(self, textInput):
        message = textInput.get()
        textInput.delete(0, tk.END)
        self.messages.insert(tk.END, "{}: {}".format(self.name, message))
        if message == "QUIT":
            self.sock.sendall("Server: {} has left the chat.".format(self.name).encode('ascii'))
            print("\nQuitting...")
            self.sock.close()
            os.exit(0)
        else:
            self.sock.sendall("{}: {} ".format(self.name, message).encode('ascii'))

def main(host, port):
    client = Client(host, port)
    receive = client.start()
    window = tk.Tk()
    window.title("Chat Client - {}".format(client.name))
    fromMessage = tk.Frame(master=window)
    scrollbar = tk.Scrollbar(fromMessage)
    messages = tk.Listbox(fromMessage, yscrollcommand=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y, expand=False)
    messages.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    client.messages = messages
    receive.messages = messages
    fromMessage.grid(row=0, column=0, columnspan=2, sticky="nsew")
    fromEntry = tk.Frame(master=window)

    textInput = tk.Entry(fromEntry)
    textInput.grid(row=0, column=0, sticky="ew")
    textInput.bind("<Return>", lambda x: client.send(textInput))
    textInput.insert(0, "Type your message here...")
    
    btnSend = tk.Button(fromEntry, text="Send", command=lambda: client.send(textInput))
    btnSend.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
    
    fromEntry.grid(row=1, column=0, padx=10, sticky="ew")
    
    fromEntry.columnconfigure(0, weight=1)
    
    window.mainloop()
    
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chatroom Server")
    parser.add_argument("--host", type=str, default="localhost", help="Host to bind the server")
    parser.add_argument("--port", type=int, default=1060, help="Port to bind the server")
    args = parser.parse_args()
    main(args.host, args.port)
    