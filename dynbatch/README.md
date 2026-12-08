# dynbatch

## 题面（可直接粘贴）

动态批处理在请求长度差异大时批数翻倍，短请求被反复推迟到末尾。目标：每个请求都被分配且批内长度和不超过上限；批数不超过「总长度除上限向上取整加 2」；元素访问次数不超过请求数的 3 倍。三项须同时成立。验收：cd dynbatch && python -m pytest tests -q

## 运行方式

```
cd dynbatch && python -m pytest tests -q
```
