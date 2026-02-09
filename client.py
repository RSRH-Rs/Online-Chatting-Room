import socket
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from threading import Thread
from pathlib import Path
import time


IP_PORT = ("127.0.0.1", 3090)

BASEPATH = str(Path(__file__).resolve().parent)


class messagePromt(tk.Frame):
    def __init__(self, _master, username, client_socket):
        super().__init__()
        self.username = username
        self.client_socket = client_socket
        self["relief"] = "sunken"
        self["bd"] = 1

        self.outPutFrame = tk.Frame(_master, relief="sunken", bd=1)
        self.outPutFrame.place(relx=0, rely=0, relwidth=1, relheight=0.8)

        self.messageEntry = tk.Entry(_master)
        self.messageEntry.place(
            relx=0, rely=0.83, relwidth=0.78, relheight=0.17
        )
        self.messageEntry.bind("<Return>", self.__send)
        self.messageEntry.focus()

        self.sendCommand = tk.Button(
            _master, text="Enter", command=self.__send
        )
        self.sendCommand.place(
            relx=0.8, rely=0.83, relwidth=0.2, relheight=0.17
        )

        self.output = scrolledtext.ScrolledText(
            self.outPutFrame,
            font=("Consolas", 9),
            state="disabled",
            wrap=tk.WORD,
        )
        self.output.place(relwidth=1, relheight=1)

        self.welcome(self.username)

        self.receive_thread = Thread(target=self.receive_messages, daemon=True)
        self.receive_thread.start()

    def __send(self, *args):
        message = self.messageEntry.get().strip()

        if message:
            try:
                self.client_socket.send(message.encode("utf-8"))
                self.messageEntry.delete(0, "end")
            except Exception as e:
                messagebox.showerror("错误", f"发送消息失败: {e}")

    def insertMessage(self, message):
        """插入带时间戳和用户名的消息"""
        self.output["state"] = "normal"
        self.output.insert("end", f"{message}\n")
        self.output["state"] = "disabled"
        self.output.see("end")

    def justInsert(self, message):
        """直接插入消息"""
        self.output["state"] = "normal"
        self.output.insert("end", f">>>{message}\n")
        self.output["state"] = "disabled"
        self.output.see("end")

    def welcome(self, username):
        self.justInsert(f"{username} 加入了聊天室!")

    def receive_messages(self):
        """接收服务器消息的线程"""
        while True:
            try:
                message = self.client_socket.recv(1024).decode("utf-8")

                if not message:
                    break

                # 在GUI中显示消息
                self.insertMessage(message)

            except Exception as e:
                print(f"接收消息错误: {e}")
                break

    def __clearPrompt(self):
        self.output["state"] = "normal"
        self.output.delete("1.0", "end")
        self.output["state"] = "disabled"


class chattingRoom:
    def __init__(self):
        self.root = tk.Tk()
        self.root.geometry("500x300")
        self.root.title("多人聊天室")
        self.client_socket = None
        self.loginPage()

    def loginPage(self):
        """登录界面"""
        self.loginFrame = tk.Frame(
            self.root, width="150", height="30", bg="#f0f0f0"
        )
        self.loginFrame.place(relx=0.35, rely=0.4)

        tk.Label(self.loginFrame, text="用户名:", bg="#f0f0f0").place(
            relx=0, rely=0, relwidth=0.3, relheight=0.5
        )

        self.inputUsername = tk.Entry(self.loginFrame, width=10)
        self.inputUsername.place(x=0, rely=0.5, relwidth=0.6, relheight=0.5)
        self.inputUsername.bind("<Return>", lambda e: self.login())
        self.inputUsername.focus()

        tk.Button(
            self.loginFrame, text="登录", command=self.login, width="10"
        ).place(relx=0.6, rely=0.5, relwidth=0.4, relheight=0.5)

    def get_username(self):
        return self.inputusername

    def login(self):
        """登录并连接服务器"""
        self.inputusername = self.inputUsername.get().strip()

        if not self.inputusername:
            messagebox.showwarning("警告", "请输入用户名！")
            return

        try:
            # 连接服务器
            self.client_socket = socket.socket(
                socket.AF_INET, socket.SOCK_STREAM
            )
            self.client_socket.connect(IP_PORT)

            self.client_socket.send(self.inputusername.encode("utf-8"))

            self.loginFrame.destroy()
            self.messagePromt = messagePromt(
                self.root,
                username=self.get_username(),
                client_socket=self.client_socket,
            )

            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

        except Exception as e:
            messagebox.showerror("连接错误", f"无法连接到服务器: {e}")

    def on_closing(self):
        """关闭窗口时断开连接"""
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
        self.root.destroy()

    def run(self):
        return self.root.mainloop()


if __name__ == "__main__":
    c = chattingRoom()
    c.run()
