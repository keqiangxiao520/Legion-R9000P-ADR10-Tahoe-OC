# Third-Party Notices

本仓库只包含原创的排查文档、脱敏配置模板、上游文件清单与下载/校验脚本。

## 不包含的内容

- **Apple 专有组件**：`IOSkywalkFamily.kext`、`IO80211FamilyLegacy.kext`、`AirPortBrcmNIC.kext` 等属于 Apple 的二进制文件不包含在本仓库中。它们应由用户从自己的 macOS 安装介质或 OpenCore Legacy Patcher 的公开 payload 获取，并遵守 Apple 的软件许可协议。
- **第三方 kext 二进制**：Lilu、VirtualSMC、AppleALC、VoodooI2C、YogaSMC、LucyRTL8125Ethernet、AirPort_RTW89 等二进制均不随本仓库分发；请从各自上游项目按许可证获取。
- **个人设备标识**：`config/config.sanitized.plist` 已将 `SystemSerialNumber`、`MLB`、`SystemUUID` 与 `ROM` 清空。使用者必须自行生成。

## 配置模板说明

`config/config.sanitized.plist` 是基于本机实测配置脱敏后的参考模板，包含 OpenCore 及社区贡献的通用配置项、CPU 补丁与显卡参数。这些配置项的知识产权与许可证归各上游项目及原作者所有；本仓库不对其另行授予超出原许可证的权利。使用者应自行核对目标平台的兼容性。

## 引用的上游项目

| 项目 | 链接 | 用途 |
| --- | --- | --- |
| OpenCorePkg | https://github.com/acidanthera/OpenCorePkg | 引导核心与 ocvalidate |
| Dortania build-repo | https://github.com/dortania/build-repo | OpenCore / Lilu 构建发布 |
| OpenCore Legacy Patcher | https://github.com/dortania/OpenCore-Legacy-Patcher | 旧版 Wi-Fi 网络栈 payload、Modern Wireless 补丁体系 |
| OCLP-CustoMac | https://github.com/kgp-macPro/OCLP-CustoMac | `AppleEthernetRL` 冲突分析与 Modern Wireless 参考 |
| AirPort_RTW89 | https://github.com/FranciumOS-org/AirPort_RTW89 | RTL8922AE 无线驱动（最终方案） |
| AirportRTW | https://github.com/souissiak1-maker/AirportRTW | 前序测试驱动与死锁修复记录 |
| LucyRTL8125Ethernet | https://github.com/Mieze/LucyRTL8125Ethernet | RTL8125 有线驱动 |
| Lilu / VirtualSMC / AppleALC | https://github.com/acidanthera | 基础 kext |
| VoodooI2C / VoodooPS2 / YogaSMC | 各自 GitHub 仓库 | 触控板、键盘与电源管理 |

## 商标

Apple、macOS、Lenovo、Legion、Realtek、NVIDIA、OpenCore 等名称和商标归各自权利人所有。本项目与上述公司或项目维护者没有隶属或赞助关系。
