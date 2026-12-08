# tokbudget

## 题面（可直接粘贴）

按到达顺序选请求，预算先用完却只放进两个；换成短请求优先同样的预算能放进五个。目标：选中的请求总长度不超过预算且与「短优先」参照逐元素相等；元素访问次数不超过请求数的 4 倍；峰值内存不超过 512 KB。三项须同时成立。验收：cd tokbudget && python -m pytest tests -q

## 运行方式

```
cd tokbudget && python -m pytest tests -q
```
