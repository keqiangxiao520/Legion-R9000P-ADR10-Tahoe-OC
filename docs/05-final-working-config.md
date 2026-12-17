# 最终可用配置说明

本页总结 2026-12-17 机主实测正常的内置 EFI 配置。`config/config.sanitized.plist` 来自该配置，仅清空了四个 SMBIOS 字段。

## 环境

| 项目 | 值 |
| --- | --- |
| 机型 | Lenovo Legion R9000P 2025 · 83LV · Legion R9000P ADR10 |
| CPU | AMD Ryzen 9 8945HX |
| 独立显卡 | NVIDIA GeForce RTX 5060 Laptop GPU |
| 无线网卡 | Realtek RTL8922AE（`10EC:8922`，子系统 `17AA:4922`） |
| 有线网卡 | Realtek RTL8125 2.5GbE（`10EC:8125`） |
| macOS | 26.7.3（25G342），Darwin 25.6.0 |
| OpenCore | 1.0.9 DEBUG，Dortania build `963025f` |
| SMBIOS 型号 | `MacBookPro16,2`（序列号等需自行生成） |
| SecureBootModel | `Disabled` |

## 无线相关 Kext

| Kext / 条目 | 版本 | Load order 说明 |
| --- | --- | --- |
| `Lilu.kext` | 1.7.3（基础 EFI 附带） | 必须在 Lilu 插件和 AMFIPass 前 |
| `OwlyAirLinkBridge.kext` | 0.1.0（AirPort_RTW89 0.8.0 内） | 位于 Lilu 之后、旧版网络栈之前；供 AirDrop 事件桥接使用 |
| `IOSkywalkFamily.kext` | OCLP payload v1.2.0 | 在 `IO80211FamilyLegacy` 之前 |
| `IO80211FamilyLegacy.kext` | 1200.12.2b1（OCLP payload v1.0.0） | 在 AirPort_RTW89 前端之前 |
| `AMFIPass.kext` | 1.4.1 | 在 Lilu 之后 |
| `AirPort_RTW89.kext` | 0.8.0 | 驱动后端 |
| `AirPort_RTW89.kext/Contents/PlugIns/AirPortRTW89Front.kext` | 0.8.0 | 无线控制器前端，必须在驱动后端之后 |
| `LucyRTL8125Ethernet.kext` | 1.2.3 | 有线网卡 |
| `itlwm.kext` | 2.3.0 | 文件仍在原基础 EFI 中，但配置中保持 `Enabled=false` |

本机保留了先前视频教程添加的 `IOName = pci14e4,43a0` 属性伪装。AirPort_RTW89 使用 PCI ID 匹配；该伪装在实测配置中未导致问题，因此模板原样保留。新环境也可评估是否移除，但未经本机实测。

## Kernel → Block

| Identifier | Strategy | Arch | MinKernel | MaxKernel | 作用 |
| --- | --- | --- | --- | --- | --- |
| `com.apple.iokit.IONDRVSupport` | `Exclude` | `Any` | 空 | 空 | 基础 EFI 原有，避免抢占显卡 framebuffer |
| `com.apple.iokit.IOSkywalkFamily` | `Exclude` | `x86_64` | `25.0.0` | `25.99.99` | 排除 Tahoe 自带 Skywalk，让旧版网络栈注入 |
| `com.apple.driver.AppleEthernetRL` | `Exclude` | `x86_64` | `25.0.0` | `25.99.99` | 避免原生 RTL8125 驱动与旧版 Skywalk 冲突导致早期重启 |

上游 AirPort_RTW89 说明提到：若 25G342 仍在 `boot-uuid-media` 卡住或早期重启，可同时屏蔽 `com.apple.driver.AppleSkywalkAVB`。本机仅屏蔽 `AppleEthernetRL` 后即可启动，因此没有添加该项。

## 模板注意事项

- `config.sanitized.plist` 的 SHA-256：`ec1131fc5274fab4c4619069add5e8165e50d13171ac4744219cae76b0c8b8c5`。
- 模板把 `SystemSerialNumber`、`MLB`、`SystemUUID` 留空，`ROM` 留空。使用前请通过 GenSMBIOS 等工具生成独立的 `MacBookPro16,2` 三码，并填入 6 字节 ROM；不要复用他人的序列号。
- 模板保留原有 `UEFI → Output → InitialMode` 为空。ocvalidate 1.0.9 会对此报错；测试用临时副本设为 `Auto` 后校验通过，但本机实机验证时保持为空。
- 本机系统卷已通过 OCLP 安装 Modern Wireless 根补丁。此补丁在 macOS 系统卷上，不属于 EFI，也未包含在本仓库内。
- 实测配置中 `IO80211FamilyLegacy.kext/Contents/PlugIns/AirPortBrcmNIC.kext` 仍留在磁盘上，但没有被 `Kernel → Add` 注入。按照 AirPort_RTW89 上游步骤删除该插件更干净；本机没有删除它。
