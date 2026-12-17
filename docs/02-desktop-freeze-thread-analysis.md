# R9000P 进入桌面后卡死的检查结果

> 历史排查记录：以下为使用 AirportRTW 2.0.0 时的线程分析。后续实测确认 2.3.2 可消除死锁但扫描为空，最终改用 AirPort_RTW89 0.8.0 后无线功能正常。见仓库 [README](../README.md)。

2026 年 12 月 17 日 · macOS Tahoe 26.7.3（25G342） · RTL8922AE · AirportRTW 2.0.0

**这次卡死发生在 Wi‑Fi 电源控制路径。** 系统的 Wi‑Fi 服务 `airportd` 有一个线程在等待自己持有的内核锁。它还占着另一把锁，连带阻塞了网络配置服务 `configd`、控制中心等 7 个进程中的 25 个线程。屏幕上的 `configd` 提示是这条等待链的结果。

这能解释网络和部分桌面功能失去响应。现有记录不能证明所有内核任务都已停机，也不能把死锁定位到某一个驱动函数。

## 时间线

| 记录时间 | 本机证据 |
| --- | --- |
| 00:15:02 | OpenCore 选择 Tahoe，成功排除系统的 IOSkywalkFamily 和 AppleEthernetRL。LucyRTL8125Ethernet、旧版 IOSkywalkFamily、IO80211FamilyLegacy、AirportRTW 2.0.0 都已注入。 |
| 00:15:30 | 本次 `wifi.log` 中已出现 `airportd` 主循环健康检查失败。在 00:15 至 00:21 的记录中，出现 182 条 `gRunLoop Health check NOT alive`，期间也有短暂的正常记录。 |
| 约 00:16:37 | 照片中的自检提示驱动已绑定，系统尚未提供可用 Wi‑Fi 接口。保存的网络配置中存在 `GPP3 → WL00 → AirportRTW → en2` 的对应关系。接口有历史记录并不说明当时可用。 |
| 00:20:37 | `configd` 的 IP 配置队列距离上次成功签到已有 102 秒。系统看门狗记录了类型 409 的进程超时报告。 |

## 完整报告里最关键的两条记录

从 macOS 数据卷只读提取了 `/Library/Logs/DiagnosticReports/configd-2026-12-17-002037.ips`。报告时间、系统版本和进程与照片一致。下表根据 `stackshot → processByPid` 中的 `waitInfo`、`turnstileInfo` 和 `threadById` 交叉核对，省略设备标识和内存地址。

| 进程和线程 | 所在队列 | 等待关系 |
| --- | --- | --- |
| configd，进程 107，线程 16885 | `IPConfigurationAgentQueue` | 等待线程 1998 持有的锁 A |
| airportd，进程 225，线程 1998 | `com.apple.wifi.power` | 等待自己持有的锁 B，报告明确记录 `thread 1998: blocked on 1998` |

锁 A 的 25 个等待线程包括 airportd 的另 19 个线程，以及 configd、wifip2pd、corecaptured、sharingd、ControlCenter 和 wifivelocityd 各 1 个线程。锁 B 的自等待另计。EFI 中未发现本次内核 panic 报告。

## 优先怀疑的驱动与验证方法

[AirportRTW 2.0.0 的 RTW89 源码](https://raw.githubusercontent.com/souissiak1-maker/AirportRTW/V2.0.0/rtw/hal_rtw89/compat/linux/completion.h)里有一条超时路径会在重新获取锁后直接返回。[2.3.2 发布说明](https://github.com/souissiak1-maker/AirportRTW/releases/tag/V2.3.2)确认修复了可能阻塞后续扫描或固件回调的锁未释放问题。这个缺陷与本机表现吻合。由于该线程部分内核栈帧无法识别，目前还不能确认这次卡死就发生在这段代码中，也不能保证直接换新版一定有效。

**建议先做一次只改变一个变量的测试，尚未执行。** 保留已能进入桌面的 AppleEthernetRL 屏蔽和其他现有设置，只把 `Kernel → Add` 中 `AirportRTW.kext` 的 `Enabled` 改为 `false`。无需删除驱动。测试时 Wi‑Fi 会暂时不可用。观察 10–15 分钟，重点看控制中心、网络设置和桌面是否仍卡死。

- 若恢复稳定，优先检查与当前旧版无线组件兼容的驱动构建。此结果支持无线驱动参与故障，仍不能区分驱动自身缺陷与组件兼容问题。
- 若仍卡死，比较下一份报告中的等待线程和锁持有者，再决定是否需要验证旧版网络组件。现阶段没有依据追加 AppleSkywalkAVB 屏蔽、改显卡或重置 NVRAM。

本轮没有更改 EFI、macOS 数据卷、E 盘或任何原有配置。内置 `config.plist` 的 SHA-256 仍为 `66af671a8427657327ea6e63b5f506fe2dc5535687114d39ae2b65cebfb61333`。本报告不包含完整进程列表、序列号或网络地址。
