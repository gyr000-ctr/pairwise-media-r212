# embquant

## 题面（可直接粘贴）

整条向量共用一个尺度时长尾误差被放大；按组算完还要把码值按位塞进整数，这一步一错整组都错。目标：反量化误差不超过该组量程除以级数的一半；每组码值必须按位宽紧凑打包成一个整数；元素访问次数不超过元素数的 5 倍。三项须同时成立。验收：cd embquant && python -m pytest tests -q

## 运行方式

```
cd embquant && python -m pytest tests -q
```
