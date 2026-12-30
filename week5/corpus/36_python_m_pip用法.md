# python -m pip用法
这是 Python 安装依赖时的常用命令笔记，关键词是 python -m pip、pip 和包管理。
推荐用 python -m pip install 包名，而不是直接敲 pip install 包名。
原因是直接输 pip 时，系统可能调用到另一个 Python 版本对应的 pip，导致包装到了 A 环境、代码却在 B 环境运行，出现「明明装了却 ModuleNotFoundError」。
python -m pip 的写法明确指定由当前 python 解释器调用它自己配套的 pip 模块，装到哪里一目了然。
查看当前解释器位置可用 python -c "import sys; print(sys.executable)"，装完包用 python -m pip list 核对。
升级 pip 自身用 python -m pip install --upgrade pip，安装指定版本用 python -m pip install chromadb==0.4.24。
在公司网络下若下载慢，可加 -i 指定内网镜像源，不建议随意关闭证书校验。
