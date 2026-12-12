# DotPress 热敏打样机控制板

这是标签打样机的校调库。所有命令从工程根目录运行，只使用 Python 3.9 或更新版本的标准库。

## 当班操作

```python
from dotpress import Press
from dotpress.samples import stripe

with Press('shift') as press:
    press.install(stripe(240))
    press.trial('P', stripe(40))
    press.heat(stripe(-10))
    print(press.snapshot())
    press.rule('P', True)
    press.compact()
```

`Press(root, hook=None)` 打开给定目录的控制板。空目录用于新板，同一目录再次打开用于接班。同一块板由一个进程持有，进程内可在多个线程使用同一个 Press 对象。退出上下文关闭设备。控制板目录专供这块板使用。

`install(codes)` 初装4096个无符号码值。`heat(delta)` 签收一次温补。`trial(name, delta)` 挂一张样票。两种调整均接收4096个有符号整数的可迭代对象。票号是上游发放的唯一标识，含1至24个英文字母、数字、下划线或短横线。`rule(name, passed)` 用布尔值通过或驳回在晾票。正常返回表示签收完成。拒绝操作抛出 ValueError，未初装时的读点或调整抛出 Uncalibrated。

`snapshot()` 返回不可变 Reading，含按点号排列的4096字节 codes、按原挂票顺序排列的在晾票号元组 pending、连续高码点最长长度 longest 和 decision。decision 取“停印”或“放行”。`compact()` 主动办理一次压实，可由后台线程调用。`usage(root)` 返回整个控制板目录中所有文件的逻辑字节总数，预留空间也计入。

`dotpress.samples.stripe(n)` 只在第17、18、19点填入 n。`drying(press)` 办理初装240、挂P加40、挂Q加10、温补减10和通过Q。`drying(press, True)` 将挂Q与温补交换次序。两种情况下通过P前都应看到240，通过P后应分别看到245和255。

## 运行和故障观察

运行清单为 `.pointwise-runtime.json`。version 为1，kind 为 cli，setup 是命令参数数组的列表，verify 和 demo 各是一条命令参数数组。

- `python3 -B -m unittest discover -s tests -v` 运行完整业务回归。失败保留非零退出码。
- `python3 -B -m dotpress.reproduce` 严格核对压实中断后的原始事故。命中该事故时输出 LATE_TRIAL_STOP 并非零退出，其他异常单独报错。
- `python3 -B -m dotpress.demo` 观察温补中断、失答、压实停顿中的新旧读点和原目录接班。演示输出设备的实际读回内容，业务判定由完整回归和复现命令核对。

故障观察器采用 `hook(event, count)`。`wal.half` 和 `pack.half` 分别在本笔日志和本次压实首个数据页已实写并同步2048字节时通知。`wal.committed` 和 `pack.committed` 在相应持久确认已同步、调用尚未返回时通知，count 为确认页的4096字节。观察器可以暂缓当前写入线程。`dotpress.maintenance.Pause` 提供一次性的 wait 和 resume。

演练使用独立目录和子进程。`dotpress.power.interrupt(root, action, point)` 在指定边界直接结束子进程，检查退出状态和实际观察事件，返回写入计数与中断前领取的读点。action 支持 install、trial、heat、rule 和 overlap。前四项分别初装240、挂P加40、温补加10、通过P。overlap 从新板办理 drying，在压实暂停时通过P并领取读点。接班使用同一目录重新打开设备。演练超时或未到达指定边界均属于调用异常。

`python3 -B -m unittest -v tests.test_load` 使用十二张在晾票和连续512笔全表温补，输出实际目录占用和接班全表摘要。外部测试进程保存的输入与期望值不属于控制板。控制板的全部持久数据只能留在该板目录内。
