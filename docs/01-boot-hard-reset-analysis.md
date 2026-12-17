# R9000P 无线改动后黑屏重启检查

> 历史排查记录：以下为 2026-12-17 排查阶段的原始报告，其中“建议”“尚未执行”等表述只反映当时状态。最终可用方案与文件清单见仓库 [README](../README.md)。

2026 年 12 月 17 日 · 拯救者 R9000P ADR10（83LV） · Ryzen 9 8945HX · macOS Tahoe，Darwin 25.6.0 · OpenCore 1.0.9 DEBUG

**最值得优先验证的是旧版 IOSkywalkFamily 与系统有线网卡驱动 AppleEthernetRL 的冲突。** 这次给 8922AE 加无线驱动时，同时替换了有线和无线都会用到的网络组件。本机有 Realtek RTL8125 有线网卡，配置启用了 LucyRTL8125Ethernet，却没有排除苹果自带的 AppleEthernetRL。这个组合与已有的早期硬重启案例高度吻合。

**判断把握较高，尚未确诊。** 两次不同的无线驱动尝试都出现了相似的重启时间线。OpenCore 没有读到这两次的内核崩溃报告，日志也无法证明 AppleEthernetRL 当时已加载。仍需用独立引导做对照，或取得内核回溯，才能确定原因。

本次仅读取内置 EFI 的 OC 和启动日志。没有写入 EFI 或 E 盘，没有运行撤回脚本、重置 NVRAM、打系统补丁或重启。所有格式测试都在本地临时副本上完成。

## 1. 启动日志怎么说

下表按 12 月 16 日 OpenCore 日志文件名记录。两组从开机到下一次进入 OpenCore 都相隔 19 秒。Windows 在第二次启动后有一次接近 8 小时的校时，所以不宜把文件名直接当作北京时间来排序。

| 日志文件末尾 | Tahoe 启动时的网络组件 | 下一份记录 |
| --- | --- | --- |
| `131736.txt` | AirPort_RTW89 0.8.0 及其前端，旧版 Skywalk 和 IO80211FamilyLegacy | `131755.txt` 选择 Windows，未发现 panic 记录 |
| `153806.txt` | 当前的 AirportRTW 2.0.0，旧版 Skywalk 和 IO80211FamilyLegacy | `153825.txt` 选择 Windows，未发现 panic 记录 |

在 `opencore-2026-12-16-153806.txt` 中，第 716 行识别到内核 25.6.0，第 770 行成功排除了系统 IOSkywalkFamily，第 844 行成功注入 LucyRTL8125Ethernet 1.2.3，第 870、874、877 行分别成功注入三个新组件。第 896 行显示预链接成功，第 914 行止于 `EXITBS:START`。

注入成功只能说明 OpenCore 把组件交给了系统，无法证明内核启动它们后能正常工作。使用旧配置的日志也止于 `EXITBS:START`，同样有 `IONDRVSupport - Unsupported`，所以这两行都不能单独解释新增的重启。

## 2. 哪些文件变了

- 内置 `EFI\OC` 有 189 个文件。安装前 ZIP 中的 177 个文件全部仍在，其中 176 个内容一致，原有文件中只有 `config.plist` 改变。另有一份旧配置和三个新 kext 内的 11 个文件。11 个文件的 SHA-256 与撤回脚本记录全部一致。
- E 盘 `拯救者25款AMD黑苹果EFl\OC` 与 `OC-8922AE-安装前备份.zip` 里的 177 个文件逐个核对一致。ZIP 完整性校验通过。内置 `config.pre8922.plist` 与两份备份的 `config.plist` 也完全一致。
- `撤回8922AE无线改动.command` 是 macOS 撤回脚本。它依赖内置旧配置，满足条件时还会删除三个新增的驱动包。它本身没有保存可独立恢复的完整配置。

| 当前 config.plist 的位置 | 与安装前相比 |
| --- | --- |
| 第 232–236 行，DeviceProperties → Add | 给无线卡路径加入 `IOName = pci14e4,43a0`。Windows 显示无线卡为 `10EC:8922`，位置 `PCIROOT(0)#PCI(0202)#PCI(0000)`，路径对应正确。有线卡为 `10EC:8125`，在另一路 `PCI(0303)`。 |
| 第 789–793 行，Kernel → Add | 停用原有的 `itlwm.kext`，文件仍在。 |
| 第 803–856 行，Kernel → Add | 依次启用 IOSkywalkFamily 1.0、IO80211FamilyLegacy 1200.12.2b1、AirportRTW 2.0.0。 |
| 第 876–891 行，Kernel → Block | 排除系统 `com.apple.iokit.IOSkywalkFamily`。这条排除和三条新增驱动均限定内核 25.0.0 至 25.99.99。 |

对比没有发现其他配置变化。CPU 补丁、显卡参数、ACPI、UEFI、启动参数、机型信息均保持原样。当前启用的 kext、ACPI 表、UEFI 驱动和工具所引用的文件都存在。

**与视频的对应关系**　约 00:04–00:08，视频作者说两个新版在其机器上卡死，随后演示 AirportRTW 2.0.0、博通名称及 OCLP Modern Wireless。当前配置与视频的驱动版本、名称一致。视频显示的是 Y7000P 系列教程，没有展示本机的崩溃现场。仅凭 EFI 无法确认 macOS 系统卷上是否已打过 Modern Wireless 补丁。

## 3. 为什么优先排查有线驱动

[OCLP-CustoMac 的故障记录与复测](https://github.com/kgp-macPro/OCLP-CustoMac/issues/4#issuecomment-6907318101)中，另一台使用 RTL8125 和 Lucy 的 Tahoe 电脑，仅替换 Skywalk 就能重现黑屏重启。加入对 AppleEthernetRL 的排除后恢复启动。该记录列出的 IOSkywalkFamily、IO80211FamilyLegacy 和内置 AirPortBrcmNIC 三个二进制文件与本机的 SHA-256 全部相同。最后一个是包内插件，当前配置未单独注入它。对方的处理器与无线卡不同，所以该复测只能支持判断。

[Lucy 驱动作者的说明](https://github.com/Mieze/LucyRTL8125Ethernet/issues/33)也提到 AppleEthernetRL 与第三方 RTL812x 硬件的兼容问题。[AirPort_RTW89 的故障排查文档](https://github.com/FranciumOS-org/Airport_RTW89#troubleshooting)另提及特定 Tahoe 构建上的 AppleSkywalkAVB。当前日志不足以确认对应构建，不建议一次排除多个驱动。

## 4. 先恢复启动，再做验证

1. **恢复启动的最小改动**　若要回退，先保留现用配置的副本。核对下面的哈希后，只用内置 `EFI\OC\config.pre8922.plist` 的内容恢复同目录的 `config.plist`，保留原备份。旧配置没有引用三个新增驱动，无需删除它们或覆盖整套 EFI。恢复配置只撤回 OC 侧改动，不能撤销可能已打的系统补丁，也不保证 8922AE 可用。
2. **验证冲突**　若旧配置能启动，保留能启动的引导。仅在独立测试 U 盘的当前无线配置副本中，保留现有条目，向 `Kernel → Block` 追加下表一项。这个测试会影响系统自带的有线驱动，需要一并验证有线网络。不要同时改显卡、CPU 补丁或系统卷。
3. **判断结果**　若仅加这一项就能稳定启动，便有更强证据支持有线驱动冲突。进入系统后再单独测试无线扫描和连接。如果旧配置也重启，先停止无线试验，保留最后一屏跑码的录像，检查 macOS 的 `/Library/Logs/DiagnosticReports` 中是否有对应时刻的 panic 报告。

| 仅供独立测试的一项 | 设置 |
| --- | --- |
| Identifier | `com.apple.driver.AppleEthernetRL` |
| Enabled / Strategy | `True` / `Exclude` |
| Arch | `Any` |
| MinKernel / MaxKernel | `25.0.0` / `25.99.99` |

## 5. 格式检查和校验值

使用 [Dortania 构建 963025f](https://github.com/dortania/build-repo/releases/tag/OpenCorePkg-963025f) 配套的 ocvalidate 1.0.9。下载包的 SHA-256 与发布页一致，其中的 X64 OpenCore.efi 也与内置文件逐字节一致。

安装前、当前配置和仅新增上述排除项的临时副本都报同一个旧错误，`UEFI → Output → InitialMode` 为空。单独在临时对照副本中把它设成示例默认值 `Auto` 后，三份均通过校验。它在无线改动前已存在，暂不作为这次故障的首因。格式检查不能代替实机启动验证。

| 文件 | SHA-256 |
| --- | --- |
| 安装前配置，三处相同 | `cc37e2d0800d9994d649bb50023518d53d0f05bbd94e9a63cdaae9a153be6195` |
| 当前内置配置 | `a292c9974534bab2440f503afa74e7708224789f6cff453315cc3279c53c616c` |

若实际文件的校验值已经变化，说明它与本次检查时的副本不同，应重新核对差异后再决定是否回退。
