Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\Elite\Desktop\hotel_with_intigarivty"
WshShell.Run "pythonw start_tunnel.py", 0, False
