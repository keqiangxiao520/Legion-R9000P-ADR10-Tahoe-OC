# R9000P 无线扫描结果为空

> 历史排查记录：以下为使用 AirportRTW 2.3.2 时的扫描问题报告。最终方案为更换 AirPort_RTW89 0.8.0，见仓库 [README](../README.md)。

2026 年 12 月 17 日 · macOS Tahoe 26.7.3（25G342） · Realtek RTL8922AE（10EC:8922） · AirportRTW 2.3.2 Ventura

**故障发生在获取热点列表这一步。** macOS 已识别无线接口，并发出了实时扫描请求。系统无线服务收到的结果数为 0，因而没有可供选择的网络。现有证据无法区分网卡没有收到信号、驱动没有把结果报告给系统，或兼容组件过滤了结果。

## 本机证据

| 检查位置 | 实际记录 |
| --- | --- |
| OpenCore 日志 `opencore-2026-12-17-113747.txt` | 驱动自身版本为 `v2.3.2`，原有 `2.0.0` 字样是注释。AppleEthernetRL 和系统 IOSkywalkFamily 两项排除均成功。 |
| 内置驱动和配置 | 驱动二进制 SHA-256 与核验过的 Ventura 2.3.2 包一致。配置与上次启用后的哈希一致。 |
| 系统网络配置和 `wifi.log` | 无线卡经 AirportRTW 注册为 `en2`。系统将它识别为 AirPort 接口，并启用了对应网络服务。 |
| 系统统一日志 | 有来自控制中心和 Wi‑Fi 设置的扫描请求，也有明确要求实时扫描的记录。无线服务的扫描状态退出记录中，93 条同时显示 `interfaceName=en2, scanResultsCount=0, inProgress=0`。这是状态记录数量，不能当成 93 次独立扫描。 |
| 自动加入服务 | 29 条记录显示 `No scan results, will not show available networks UI`。这与用户看到的空列表一致。 |
| 系统启动快照 | 指定快照的 OCLP 记录中包含 Modern Wireless、25G342 和资源标识 13.7.2-25。快照中可读到 IO80211、WiFiPeerToPeer 两个框架的可执行文件及 wifip2pd。 |

本次引导至下一次选择 Windows 约 4 分 30 秒。用户未观察到卡死，日志有无线服务健康检查正常的记录。本次结果不能代替长时间稳定性测试。macOS 与 OpenCore 的日志时钟相差约 8 小时，以上按同一轮引导核对。

## 这些结果对排查意味着什么

- `wifi.log` 有后台扫描卸载配置失败（I/O 错误 5），它不是前台扫描返回码。仅凭这条记录无法认定天线损坏或某个驱动函数出错。
- [Modern Wireless 补丁定义](https://github.com/kgp-macPro/OCLP-CustoMac/blob/main/opencore_legacy_patcher/sys_patch/patchsets/hardware/networking/modern_wireless.py)与本机的安装记录相符。未见需要重复打补丁的证据。文件存在仍不能保证运行时兼容。
- [同型号同构建的扫描问题](https://github.com/souissiak1-maker/AirportRTW/issues/17)使用原生 Tahoe 2.3.3。它也报告零热点，但与本机的 Ventura 2.3.2 运行方式不同，不能据此认定本机也发生了相同的超时。

## 建议的下一次测试

1. 若尚未验证附近信号，可用手机开启可见的 2.4 GHz 个人热点，先用另一台设备确认能看见，再靠近电脑观察 Wi‑Fi 列表。如能看到手机，优先排查原路由器的频段和信道。
2. 如果近距离热点仍不可见，优先用独立引导盘测试另一项目 [AirPort_RTW89 0.8.0](https://github.com/FranciumOS-org/AirPort_RTW89/releases/tag/v0.8.0-BETA)，不要叠加两套驱动。该机上次试它时尚未屏蔽 AppleEthernetRL，启动已中断，未能验证扫描功能。[同卡用户曾报告 0.7.1 可连接](https://github.com/FranciumOS-org/AirPort_RTW89/issues/9#issuecomment-7091533369)，这不保证本机成功。
3. 保留内置 EFI 作为回退点。分别验收稳定性、能否看到附近热点、能否连接、能否访问互联网。

本次只读检查未修改 EFI、macOS 分区、E 盘或系统设置。记录不包含热点名、设备地址、序列号或完整系统日志。
