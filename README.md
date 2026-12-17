# Legion R9000P 2025 (ADR10) macOS Tahoe 无线修复记录

适用于联想拯救者 R9000P 2025（83LV / ADR10，Ryzen 9 8945HX + RTL8922AE + RTL8125）在 macOS Tahoe 上的 OpenCore 配置公开参考。

本仓库是一个**脱敏、可复现的配置与排查文档仓库**：包含可工作的配置模板、失败分析、上游文件清单与校验/检查脚本。它不包含任何苹果专有二进制、第三方 kext 二进制或个人 SMBIOS 数据。

> 2026-12-17 机主实机反馈：按本仓库记录的最终方案（AirPort_RTW89 0.8.0 + 保留 AppleEthernetRL 排除）测试后，系统运行与 Wi‑Fi 均正常。

## 适用环境

| 项目 | 值 |
| --- | --- |
| 机型 | Lenovo Legion R9000P 2025 · Model `83LV` · SystemFamily `Legion R9000P ADR10` |
| CPU | AMD Ryzen 9 8945HX（Zen 4） |
| 独显 | NVIDIA GeForce RTX 5060 Laptop GPU |
| 无线网卡 | Realtek RTL8922AE WiFi 7（`10EC:8922`，子系统 `17AA:4922`） |
| 有线网卡 | Realtek RTL8125 2.5GbE（`10EC:8125`） |
| macOS | Tahoe 26.7.3（25G342），Darwin 25.6.0 |
| OpenCore | 1.0.9 DEBUG（Dortania build `963025f`） |
| SMBIOS | `MacBookPro16,2`（本仓库模板不含序列号） |
| OCLP 系统补丁 | Modern Wireless（需自行按 OCLP 文档处理，不在 EFI 仓库中） |

完整配置说明见 [docs/05-final-working-config.md](docs/05-final-working-config.md)。

## 问题与结论

1. **原 AirportRTW 方案启动后黑屏重启**：旧版 `IOSkywalkFamily` 与系统原生 `com.apple.driver.AppleEthernetRL` 冲突（本机有 RTL8125）。加入 `AppleEthernetRL` 的 `Exclude` 后可通过启动阶段。详见 [黑屏重启排查](docs/01-boot-hard-reset-analysis.md)。
2. **进入桌面数分钟后死机、控制中心卡住**：AirportRTW 2.0.0 的 Wi‑Fi 电源管理线程发生自等待死锁，阻塞 `configd` 等多个进程。详见 [线程分析](docs/02-desktop-freeze-thread-analysis.md)。
3. **AirportRTW 2.3.2 不再死机但扫描为空**：系统收到扫描请求但结果数始终为 0。详见 [扫描排查](docs/03-wifi-scan-empty-report.md)。
4. **最终可用方案**：改用 AirPort_RTW89 0.8.0（含 `AirPortRTW89Front`），同时保留 `IOSkywalkFamily` 和 `AppleEthernetRL` 两条 `Exclude`。详见 [AirPort_RTW89 安装记录](docs/04-airport_rtw89-install-log.md)。

## 最终生效的 Kernel 配置

`Kernel → Add`（无线相关，按加载顺序）：

1. `Lilu.kext`
2. `OwlyAirLinkBridge.kext`
3. `IOSkywalkFamily.kext`
4. `IO80211FamilyLegacy.kext`
5. `AMFIPass.kext`
6. `AirPort_RTW89.kext`
7. `AirPort_RTW89.kext/Contents/PlugIns/AirPortRTW89Front.kext`

配套有线驱动：`LucyRTL8125Ethernet.kext` 1.2.3。`itlwm.kext` 留在基础 EFI 中但 `Enabled=false`；旧的 `AirportRTW.kext` 已移除。

`Kernel → Block`（启用项）：

| Identifier | Strategy | MinKernel | MaxKernel |
| --- | --- | --- | --- |
| `com.apple.iokit.IOSkywalkFamily` | `Exclude` | `25.0.0` | `25.99.99` |
| `com.apple.driver.AppleEthernetRL` | `Exclude` | `25.0.0` | `25.99.99` |

另有基础 EFI 原有的 `com.apple.iokit.IONDRVSupport` 排除项。详细说明见 [最终配置文档](docs/05-final-working-config.md)。

## 仓库内容

| 路径 | 说明 |
| --- | --- |
| `config/config.sanitized.plist` | 实测配置的脱敏模板（SMBIOS 序列号、MLB、UUID、ROM 已清空） |
| `docs/01-...md` ～ `docs/05-...md` | 排查报告、安装记录与最终配置说明 |
| `upstream/manifest.json` | 已验证版本的上游下载地址与 SHA-256 |
| `scripts/download-verified.ps1` | 下载上游压缩包并强制校验 SHA-256 |
| `scripts/check-config.py` | 检查配置中的无线 kext、加载顺序、Block 项和可选文件目录 |
| `NOTICE.md` | 第三方组件、版权与版权限制说明 |

## 复现步骤

> 务必先备份当前能启动的 EFI（最好用独立 U 盘验证），不要在唯一的启动盘上直接实验。

1. **下载并校验上游文件**

   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts/download-verified.ps1
   ```

   默认只下载必需项；加 `-IncludeOptional` 会一并下载诊断工具与 OpenCore DEBUG。脚本会拒绝 SHA-256 不匹配的文件。

2. **准备基础 EFI 与依赖 Kext**

   - 从你自己的同机型可用 EFI 或上游项目获取其余基础 kext（Lilu、VirtualSMC、AppleALC、VoodooI2C、YogaSMC、LucyRTL8125Ethernet 等）。本仓库不分发这些二进制。
   - 按 `manifest.json` 从 OCLP payload 取得 `IOSkywalkFamily.kext`、`IO80211FamilyLegacy.kext`、`AMFIPass.kext`。这些插件包含苹果版权代码，请从上游自行下载。
   - 将 `AirPort_RTW89-0.8.0.zip` 解压出的 `AirPort_RTW89.kext` 整个复制到 `EFI/OC/Kexts/`，并把其中的 `Contents/PlugIns/OwlyAirLinkBridge.kext` 单独复制到 `EFI/OC/Kexts/OwlyAirLinkBridge.kext`（与上游安装脚本一致）。
   - 建议删除 `IO80211FamilyLegacy.kext/Contents/PlugIns/AirPortBrcmNIC.kext`（上游步骤；本机实测时它仅留在磁盘未被注入）。
   - 移除旧的 `AirportRTW.kext`，保持 `itlwm.kext` 停用。Lilu 需为 1.7.3 或满足 OwlyAirLinkBridge 的版本要求。

3. **应用配置模板**

   - 参考 `config/config.sanitized.plist`，或直接将其复制为 `EFI/OC/config.plist` 后修改。
   - 用 GenSMBIOS 等工具为 `MacBookPro16,2` 生成**你自己的** `SystemSerialNumber`、`MLB`、`SystemUUID`，并设置 6 字节 `ROM`，填入 `PlatformInfo → Generic`。
   - `SecureBootModel` 保持 `Disabled`；`csr-active-config`、启动参数、CPU 补丁与显卡参数均沿用模板。
   - 模板中的 `UEFI → Output → InitialMode` 保持为空（与实测配置一致）；ocvalidate 1.0.9 会提示该项，设为 `Auto` 可通过格式校验。

4. **检查配置与文件**

   ```bash
   python3 scripts/check-config.py --config config/config.sanitized.plist --allow-placeholder-smbios
   # 填入自己的 SMBIOS 后，可同时检查 Kext 文件：
   python3 scripts/check-config.py --config /path/to/config.plist --oc-root /path/to/EFI/OC
   ```

   脚本会检查加载顺序、冲突驱动、两条 Block 规则、SMBIOS 占位情况与 kext 文件；也可以把 OpenCore 1.0.9 包中的 `ocvalidate` 用作格式检查。

5. **先测试再长期使用**

   从 U 盘引导验证：能稳定进入桌面 10–15 分钟 → Wi‑Fi 列表能扫描到热点 → 能连接并上网。失败时恢复旧 EFI。

## 已知限制与注意事项

- 本仓库仅针对上述硬件/系统组合验证；其他 Ryzen 平台或网卡需自行测试。
- 本机未安装蓝牙侧 `BroadTek.kext`，AirDrop/Handoff 未作为本次验证项目；`OwlyAirLinkBridge` 仅保证与驱动配套。
- 如果 25G342 仍然在启动早期重启，可参考上游 AirPort_RTW89 说明，评估额外屏蔽 `com.apple.driver.AppleSkywalkAVB`；本机不需要。
- 本机保留了早先教程的 `IOName = pci14e4,43a0` 属性伪装。AirPort_RTW89 通过 PCI ID 匹配，当前配置实测可用；删除伪装的方案未经本机验证。
- 模板中的 `UEFI → Output → InitialMode` 为空，是原配置遗留问题；ocvalidate 1.0.9 会报告。是否改为 `Auto` 请自行测试。
- 不要在公共 issue/仓库中贴出你的 `SystemSerialNumber`、`MLB`、`SystemUUID`、`ROM`、磁盘 UUID 或完整 OpenCore 日志。

## 上游与致谢

- [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg)（Acidanthera）与 [Dortania build-repo](https://github.com/dortania/build-repo)
- [AirPort_RTW89](https://github.com/FranciumOS-org/AirPort_RTW89)（本方案核心驱动，v0.8.0-BETA）
- [AirportRTW](https://github.com/souissiak1-maker/AirportRTW)（前序测试与死锁线索）
- [OCLP-CustoMac](https://github.com/kgp-macPro/OCLP-CustoMac)（`AppleEthernetRL` 冲突案例）
- [OpenCore Legacy Patcher](https://github.com/dortania/OpenCore-Legacy-Patcher)（旧版 Wi-Fi 网络栈 payload）
- [LucyRTL8125Ethernet](https://github.com/Mieze/LucyRTL8125Ethernet)（Mieze）
- 以及 Lilu、VirtualSMC、VoodooI2C、YogaSMC 等上游项目

第三方组件与版权说明见 [NOTICE.md](NOTICE.md)。

## 许可证

本仓库原创文档与脚本采用 [MIT License](LICENSE)。仓库不分发第三方二进制或苹果组件；如引用或下载第三方项目，请遵守其各自许可证。
