# kvprune

## 题面（可直接粘贴）

KV 缓存剪枝按分数排序时把同分项顺序打乱，保留集合每次运行都不同，重要位置被误删。目标：保留的索引与按分数降序（同分取小索引）取前 k 个完全一致；元素访问次数不超过条数的 3 倍；峰值内存不超过 512 KB。三项须同时成立。验收：cd kvprune && python -m pytest tests -q

## 运行方式

```
cd kvprune && python -m pytest tests -q
```
