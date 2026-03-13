# ai_test

这个仓库现在包含两个示例程序：

- `app/`：Python 命令行计算器 + 单元测试
- `tetris_test/`：本地 Web 俄罗斯方块服务，游戏结束后把积分写入 TiDB Cloud Zero，并提供排行榜

## 1) 计算器程序（app）

### 运行

```bash
cd /Users/likun/Documents/test_codex/ai_test
python3 app/calculator.py add 2 3
python3 app/calculator.py sub 8 2
python3 app/calculator.py mul 4 5
python3 app/calculator.py div 10 2
```

### 测试

```bash
cd /Users/likun/Documents/test_codex/ai_test
python3 -m unittest discover -s app/tests -t . -v
```

## 2) 俄罗斯方块 + TiDB 排行榜（tetris_test）

### 功能

- 输入用户名后开始游戏
- 每消除一行加 `1` 分
- 游戏结束自动将 `{username, score}` 持久化到 TiDB
- 提供排行榜 API 并在页面展示

### 初始化 TiDB Cloud Zero（按 https://zero.tidbcloud.com/SKILL.md 流程）

> 脚本会调用 `POST https://zero.tidbapi.com/v1beta1/instances` 创建一个 Zero 实例，并自动写入本地 `.env`。

```bash
cd /Users/likun/Documents/test_codex/ai_test/tetris_test
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python provision_tidb_zero.py
```

运行后会在 `tetris_test/.env` 生成连接配置（已被 `.gitignore` 忽略，不会提交）。

### 启动服务

```bash
cd /Users/likun/Documents/test_codex/ai_test/tetris_test
source .venv/bin/activate
python server.py
```

默认端口：`8000`（可通过 `.env` 中 `APP_PORT` 修改）

打开浏览器：

- [http://127.0.0.1:8000](http://127.0.0.1:8000)
- 健康检查：[http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health)
- 排行榜 API：[http://127.0.0.1:8000/api/leaderboard](http://127.0.0.1:8000/api/leaderboard)

## 3) 目录结构

```text
.
├── app
│   ├── __init__.py
│   ├── calculator.py
│   └── tests
│       └── test_calculator.py
└── tetris_test
    ├── provision_tidb_zero.py
    ├── requirements.txt
    ├── server.py
    └── static
        ├── index.html
        └── tetris.js
```
