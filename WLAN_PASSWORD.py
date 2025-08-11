import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import ctypes
import sys

class NetworkConfigurator:
    def __init__(self, root):
        self.root = root
        self.root.title("网络配置工具")
        self.root.geometry("300x200")
        self.root.resizable(False, False)
        self.interfaces = self.get_network_interfaces()
        self.create_widgets()
    
    def get_network_interfaces(self):
        interfaces = []
        try:
            result = subprocess.check_output("netsh wlan show profiles", shell=True, text=True,encoding='utf-8')
            for line in result.splitlines():
                if "所有用户配置文件" in line or "All User Profile" in line:
                    parts = line.split(":")
                    if len(parts) >= 1:
                        interface_name = parts[1].strip()
                        interfaces.append(interface_name)
                        print(interface_name)
        except Exception as e:
            messagebox.showerror("错误", f"获取列表失败: {str(e)}")
        
        return interfaces
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="选择SSID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        self.interface_var = tk.StringVar()
        self.interface_combobox = ttk.Combobox(main_frame, textvariable=self.interface_var)
        self.interface_combobox['values'] = self.interfaces
        if self.interfaces:
            self.interface_combobox.current(0)
        self.interface_combobox.grid(row=0, column=1, sticky=tk.W+tk.E, pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="查看密码", command=self.apply_settings).grid(row=0, column=0, padx=10)

        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        ttk.Label(main_frame, textvariable=self.status_var).grid(row=7, column=0, columnspan=2, sticky=tk.W+tk.E, pady=10)
    
    
    def apply_settings(self):
        ssid = self.interface_var.get()
        try:
            ssid_cmd = f"netsh wlan show profiles \"{ssid}\" key=clear"
            result = subprocess.check_output(ssid_cmd, shell=True, text=True,encoding='utf-8')
            for line in result.splitlines():
                if "关键内容" in line or "Key Content" in line:
                    parts = line.split(":")
                    if len(parts) >= 1:
                        ssid_name = parts[1].strip()
            self.status_var.set(f"密码: {ssid_name}")
        except Exception as e:
            self.status_var.set(f"密码: 不存在")

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            sys.executable,
            " ".join(sys.argv),
            None,
            0
        )
        sys.exit(0)

if __name__ == "__main__":
    run_as_admin()  
    root = tk.Tk()
    app = NetworkConfigurator(root)
    root.mainloop()