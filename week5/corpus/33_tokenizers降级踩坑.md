# tokenizers降级踩坑
这是搭建本地 embedding 和 RAG 环境时遇到的 Python 依赖冲突笔记，涉及 tokenizers 降级。
现象是安装或导入 transformers 时报错，提示 tokenizers 版本不兼容，常见字样为 DLL load failed 或 cannot import name，有时则提示需要 Rust 编译环境。
原因是 transformers 与 tokenizers 存在版本配对关系，装新包时 pip 把 tokenizers 升到了不匹配的版本，或者反过来需要降级。
处理方法是先看报错里要求的版本区间，再用 pip install "tokenizers==0.13.3" 这类命令固定版本，而不是盲目升级全部包。
降级后建议用 python -c "import transformers, tokenizers; print(transformers.__version__, tokenizers.__version__)" 验证两者能同时导入。
每次改依赖前先 pip freeze 保存一份当前环境清单，出问题能快速回退。
更稳妥的做法是为每个练习项目单独建虚拟环境，避免不同项目的依赖互相污染。
