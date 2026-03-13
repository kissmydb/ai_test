# ai_test

一个最小可运行的测试项目，包含：

- 一个命令行计算器程序
- 一组单元测试（`unittest`）

## 项目结构

```text
.
├── calculator.py
└── tests
    └── test_calculator.py
```

## 运行程序

```bash
python3 calculator.py add 2 3
python3 calculator.py sub 8 2
python3 calculator.py mul 4 5
python3 calculator.py div 10 2
```

## 运行测试

```bash
python3 -m unittest discover -s tests -v
```
