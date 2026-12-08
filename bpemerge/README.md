# bpemerge

## 题面（可直接粘贴）

BPE 合并顺序不确定，同一段文本两次合并得到不同词表，重建后与逐轮最大频次合并的结果对不上。目标：合并结果与逐轮取最高频次（同频取字典序小者）参照逐元素相等；元素访问次数不超过词元数的 20 倍；峰值内存不超过 512 KB。三项须同时成立。验收：cd bpemerge && python -m pytest tests -q

## 运行方式

```
cd bpemerge && python -m pytest tests -q
```
