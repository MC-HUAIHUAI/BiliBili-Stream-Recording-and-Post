"""B 站直播录播 + 自动投稿工具 —— 程序入口（深色现代界面 / customtkinter）。"""

import ctypes
import sys

from version import VERSION  # noqa: F401  兼容旧代码里的 from app import VERSION

from ui.main_window import APP_TITLE, App  # noqa: F401

# 进程互斥锁：安装/卸载程序靠它判断本程序是否在运行（Inno 的 AppMutex / WiX 的 CloseApplication）
APP_MUTEX_NAME = "BiliStreamRecorderAppMutex"
_mutex_handle = None


def _acquire_app_mutex() -> None:
    global _mutex_handle
    if sys.platform != "win32":
        return
    try:
        kernel32 = ctypes.windll.kernel32
        _mutex_handle = kernel32.CreateMutexW(None, False, APP_MUTEX_NAME)
    except Exception:
        _mutex_handle = None


def main() -> None:
    _acquire_app_mutex()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
