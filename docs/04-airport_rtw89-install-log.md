# AirPort_RTW89 0.8.0 安装记录

2026 年 12 月 17 日 · 拯救者 R9000P ADR10 · macOS Tahoe 26.7.3（25G342）

按 AirPort_RTW89 项目官方 `efi/install.sh` 与 `efi/configure.py` 的要求完成了驱动替换。安装后由机主重启实测，2026-12-17 反馈系统运行和 Wi‑Fi 均正常。

## 与安装前的差异

内置 `EFI\OC` 只改动了以下位置，其余文件逐项核对后保持不变。

- `Kexts\AirportRTW.kext` 已移除，安装前已做个人备份（未随仓库发布）。
- 新增 `Kexts\AirPort_RTW89.kext` 及其中自带的 AirPortRTW89Front 前端和 OwlyAirLinkBridge 插件，共 15 个文件均与官方发布包逐字节一致。
- 新增独立的 `Kexts\OwlyAirLinkBridge.kext`，版本与驱动配套。
- `config.plist` 改动如下。
  - `Kernel → Add` 删除 AirportRTW.kext 条目，插入 AirPort_RTW89.kext 和 AirPortRTW89Front 前端两条，并在 Lilu 之后插入 OwlyAirLinkBridge 条目，加载顺序满足官方要求。
  - 保留原有三条 `Kernel → Block`，AppleEthernetRL 和系统 IOSkywalkFamily 的排除仍然启用。
  - 其余部分包括启动参数、ACPI、显卡参数、机型信息、网卡名称伪装均未改动。

## 安装前校验

- 发布包 `AirPort_RTW89-0.8.0.zip` 的 SHA-256 与官方发布页一致。
- Lilu 1.7.3、AMFIPass 1.4.1，满足新驱动的要求。
- 现有的 IOSkywalkFamily 和 IO80211FamilyLegacy 与项目所链接的版本逐字节相同，无需更换。
- 新配置经配套 ocvalidate 检查，只有改动前就存在的 InitialMode 提示。

## 备份与回退

- 个人备份压缩包包含安装前的 config.plist 和完整 AirportRTW 2.3.2 驱动。
- 回退时只需恢复该压缩包中的 config.plist 和 Kexts\AirportRTW.kext，并删除两个新驱动目录。
- 此前验证过 AirportRTW 2.3.2 加 AppleEthernetRL 屏蔽可正常进桌面。

## 重启后验收

1. 正常进入桌面，持续使用稳定。
2. Wi‑Fi 菜单可以正常扫描附近热点并连接。
3. 连接后可以正常访问互联网。

AirDrop 和 Handoff 依赖蓝牙组件 BroadTek，本次未安装，Wi-Fi 本身不受影响。
