# Microduck

目标：沿 fanhao 飞特 HD-1910 主线，完成 Microduck 遥控行走、真实摄像头与 ToF 接入，保留自训练与云端自然对话扩展能力。

| 现在要做什么 | 直接打开 | 当前状态 |
|---|---|---|
| 看进度、挑下一步任务 | 本文 [A. 当前进展](#a-当前进展总览) · [待完成](#待完成) | **实机已首走、喇叭已出声**；下一步：首走备份 → 摄像头/ToF |
| 查物料、硬件版本、标定与验收 | [01_BOM与实机台账](01_docs/01_BOM与实机台账.md) | 已更新至首走/发声状态；待回填逐关节零位与整机称重 |
| 实机运维、备份、相机/ToF、训练命令 | [02_实机运维与扩展](01_docs/02_实机运维与扩展.md) | 常用 IP/SSH、备份路径、相机/ToF 接线与 Jetson 命令汇总 |
| 查 10 个现成动作与倒地恢复边界 | [03_动作模型清单](01_docs/03_动作模型清单.md) | 10 个 ONNX 已校验在本地；`walk` 含 VelStand 倒地恢复 |
| 连接机器人 Studio / 音效页 | [主控同网](http://172.20.10.9:8000/) · [Tailscale](http://100.97.155.75:8000/) · [本地音效页](http://127.0.0.1:8091/) | 音效页运行 [duck_sounds.py](08_local_web/duck_sounds.py) 启动 |
| 打开本机自启调试页 / ToF 接线图 | [舵机调试台](http://127.0.0.1:8080/) · [Studio 演示](http://127.0.0.1:18080/) · [ToF 接线图](http://127.0.0.1:18080/tof-wiring.html) | 计划任务 `Microduck-Local-Web` 后台运行中，见 [08_local_web](#08_local_web) |
| 在电脑跑 MuJoCo 四动作仿真预览 | [Start-CPU.cmd](03_assets/sim_demo_win/Start-CPU.cmd) · [Jetson 预览](http://192.168.55.1:8080/) | Windows 原生直接看 fanhao 四成品动作；Jetson 需先起预览服务 |
| 查历史路线切换、原版对比与 CAD 审计 | [历史结论与风险归档](90_archive/历史结论与风险归档.md) | 备查归档，日常无需打开 |

---

## 基准与结论

### A. 当前进展总览

**实机已完成首走并确认喇叭发声。** 主控为 Radxa ZERO 3W（1GB）+ fanhao `20261027` 镜像 + 人人可做机器人 HAT/IMU/HUB + 15 颗飞特 HD-1910-C001。下一步优先完成**首走收尾与整卡备份**，随后接入**真实摄像头**与 **ToF**。

| 板块 | 当前状态 | 剩余重点 |
|---|---|---|
| 实机运动 | 15/15 舵机（ID 10–14/20–24/30–34，保护寄存器 19=13）与总线 IMU `imu_to_dxl` 读通，**已完成实机首走** | 补测方向/停止/失联卸力、回填标定值、备份 `/etc/robot/` 与整卡 |
| 音频 | HAT 声卡 `aic3104` 试音通过；独立音效页 [duck_sounds.py](08_local_web/duck_sounds.py) 上线（8 音效） | 核起声延迟与 Studio 内嵌；云端自然对话（`xiaozhi_linux_rs`）列扩展 |
| 摄像头与 ToF | 已购 DECXIN IMX219 与 VL53L5X；眼圈源文件已定位；ToF 接线页已上线 | 眼圈改件打印验配 → `robotd.toml` 切 `source="camera"`；ToF 接 HAT J5 测距 |
| 机械与补打 | 飞特 v2.2 总装与打印资料齐全；风扇上壳与滑轮支架两单嘉立创审核报薄壁/收缩风险 | 决策嘉立创两单或改桌面 FDM；滑轮鞋与普通脚底分开验收 |
| 自训练 | Windows RTX 5080 与 Jetson AGX Orin 均跑通 `mjlab`；四教师蒸馏脚本 `train_joint_distill.py` 短测通过 | Jetson 跑 300 轮蒸馏、动作完成度评估、带合同 ONNX 导出与 Sim2Real |

#### 目录结构

```text
Microduck/
├── 01_docs/                        3 份现行核心文档与 7 张实物证据图
│   ├── evidence/                   装配照、订单截图、镜头配合与嘉立创审核原图
│   ├── 01_BOM与实机台账.md          采购主表、补打记录、硬件台账、15 舵机标定与验收表
│   ├── 02_实机运维与扩展.md         入口红线、备份恢复、相机/ToF、音频对话与训练命令
│   └── 03_动作模型清单.md           10 个现成 ONNX 边界与倒地恢复说明
├── 02_cad/                         机械 CAD 与打印资料（已清除重复包与锁文件）
│   ├── assembly_print/             21 页装配 PDF、组件爆炸图、Bambu 3MF 与零位支架
│   ├── cad_v2.2/                   飞特 SolidWorks 总装与 13 个改动件 STEP
│   └── roller_skates/              kissqy 滑轮鞋 STL 与原始摆盘 3MF
├── 03_assets/                      实机与仿真核心资产
│   ├── images/                     本地回退镜像 fanhao_20261023c（679 MB）
│   ├── models/                     10 个已验 SHA256 的成品 ONNX 动作模型
│   └── sim_demo_win/               Windows 原生 MuJoCo 3.6 四动作演示包
├── 04_upstream/                    唯一可拉取的 fanhao 上游仓库（master）
├── 08_local_web/                   Windows 登录自启网页服务与独立音效脚本（原路径不动）
├── 90_archive/                     极简归档：历史结论精要与小智语音客户端参考
├── 调试记录/                        实机首走与后续实拍视频（本地留存，Git 忽略）
└── README.md                       本项目唯一总入口与工作记录
```

### B. 常用文件与拉取命令

| 用途 | 路径 / 命令 |
|---|---|
| SolidWorks 完整总装 | [00-microduck装配体-FT2026.9.23.SLDASM](02_cad/cad_v2.2/SolidWorks-FT2026-10-20/00-microduck装配体-FT2026.9.23.SLDASM)（保留同级零件目录打开） |
| 摄像头面板与眼圈修改 | 面板 [face_part_面部零件-FT.SLDPRT](02_cad/cad_v2.2/SolidWorks-FT2026-10-20/face_part_面部零件-FT.SLDPRT) · 眼圈 [noenoeil_眼睛-FT.SLDPRT](02_cad/cad_v2.2/SolidWorks-FT2026-10-20/noenoeil_眼睛-FT.SLDPRT)（API 核实为 324 个平面，建议另存副本修改） |
| Bambu Studio 打印工程 | [microduck-飞特版-BambuStudio2026-10-20.3mf](02_cad/assembly_print/打印/microduck-飞特版-BambuStudio2026-10-20.3mf) |
| 拉取 fanhao 上游最新提交 | `git -C .\04_upstream\microduck-replica pull --ff-only`（当前停在 `2852bcc`） |
| 启动 Windows 四动作演示 | `& 'E:\HuanCun\Desktop\Microduck\03_assets\sim_demo_win\Start-CPU.cmd'` |

### C. 核心结论与实测记录（K124–K165）

历史结论 K1–K123（路线切换、早期采购更替、CAD v2.2 64 条几何审计明细等）已精简归入 [历史结论与风险归档](90_archive/历史结论与风险归档.md) 与 [01_BOM与实机台账](01_docs/01_BOM与实机台账.md)；以下保留实机与训练关键结论：

- **K124–K127**：2026-11-10 在原生 Windows（RTX 5080）与 Jetson AGX Orin 64GB 均跑通 `mjlab` / MuJoCo Warp HD1910 训练，无需 WSL2；Jetson 已开 MAXN 锁频（短时 11,652 FPS），并建好 TensorBoard（`:6006`）与动作预览入口（`:8080`），命令见 [02_实机运维与扩展](01_docs/02_实机运维与扩展.md#五自训练导出与-sim2real)。
- **K128**：2026-11-10 通过 SolidWorks COM 只读核实 `noenoeil_眼睛-FT.SLDPRT` 为 324 平面分面实体（0 圆柱面），镜头穿不过现有孔（[实拍](01_docs/evidence/camera_lens_fit.png)、[SW 截图](01_docs/evidence/eye_facets_sw.png)）；由用户另存修改并少量试打验配。
- **K129–K139**：2026-11-11 在 Jetson 运行四动作联合 PPO（行走倒地恢复、坐站、前滚、低头拾物，65 维观测，共享 `nconmax=80`），停训于 `model_2750.pt`；无窗口回放显示行走多未迈步、坐姿与翻滚完成度不足，故转向教师蒸馏路线。
- **K142–K147**：2026-11-11 在 Jetson 仿真闭环验收 fanhao 四份成品 ONNX（行走 57–63 cm、趴倒 2.4 s 起身、坐站 6/6、前滚 6/6、低头 6/6）；接入备用 Luwu 拾物教师并建好四教师联合蒸馏脚本 `train_joint_distill.py`（4096 环境 1 轮短测误差均降）；同期部署 Windows 原生演示包 `03_assets/sim_demo_win/`。
- **K149–K153**：2026-11-12 用 balenaEtcher 将 `microduck-replica-20261027.img.xz`（SHA256 `91ab5550e0f409d634722718a638d6e9615412b779b5d26c0af5c777056d0194`）写入 64GB TF 卡，ZERO 3W 启动开出 `Microduck-9c2a` 热点；确认校园网 `web.wlan.bjtu` 存在认证与隔离不适合配网，后改连 `xlx`。
- **K154–K156**：2026-11-13 Windows 舵机调试台（Adapter A V3.1，COM10，1 Mbps）191 帧全检 15 颗舵机（6.0–6.3 V），将寄存器 19 由 4 改为 13（启用过热/过流/过压保护），断电重启读回全通过；14 号右踝低速试动回读 190→209→191 并确认卸力。
- **K158–K161**：2026-11-14 ZERO 接入 Wi-Fi `xlx`（`172.20.10.9`），Tailscale 入口 `100.97.155.75:8000` 经中继偶发超时；HAT 接线后 Studio 读通 15/15 舵机与总线 IMU `imu_to_dxl`（读错 0）。
- **K162**：2026-11-14 **用户确认实机首走成功**，原视频存档于 [调试记录](调试记录/ee71f949586d841accd5f18e90dd34b0_raw.mp4)；方向、停止与失联卸力逐项数据待补记。
- **K163–K164**：2026-11-14 通过 SSH 经 HAT 声卡 `aic3104` 实测播放双音、Pollen 笑声与不耐烦成功；上线 Windows 独立音效页 [duck_sounds.py](08_local_web/duck_sounds.py)（`http://127.0.0.1:8091/`，含 8 种音效，7 段 WAV 已存板端 `/home/radxa/.local/share/microduck-sounds`）。
- **K165**：2026-12-01 完成全仓库精简重整：删除重复 kissqy 仓库、废弃 R1 镜像、已解压大压缩包、旧参考仓库及 24 MB 轮转日志；7 份零散笔记合并为 `01_docs/` 3 份现行文档与极简 `90_archive/`；修复全部 4 处原 `90_sources` 死链并更新 Windows 演示包快捷方式；将 `调试记录/*.mp4` 写入 `.gitignore`，清理 11-14 遗留 Codex 快照引用并执行 `git gc`，`.git` 由 328 MB 降至 55 MB，整目录由 ~4.79 GB / 12,000+ 文件精简至 ~1.94 GB / 3,335 文件。

---

## 已完成

- [x] 2026-12-01：彻底精简目录、合并文档、同步首走/音效进度、修复死链与瘦身 Git 对象，对应 K165。
- [x] 2026-11-14：完成实机首走、确认 HAT 声卡发声并上线本地音效页，对应 K161–K164。
- [x] 2026-11-13：完成微雪台架 15 颗舵机唯一 ID 与保护寄存器断电复核，对应 K154–K156。
- [x] 2026-11-12：完成 `20261027` 系统卡烧录及 ZERO 3W 首启，对应 K149–K153。
- [x] 2026-11-11：完成四成品 ONNX 仿真验收、四教师蒸馏入口短测与 Windows 原生演示包部署，对应 K129–K147。
- [x] 2026-11-10：打通原生 Windows/Jetson 训练环境、定位摄像头眼圈模型并完成 `08_local_web` 自启部署，对应 K124–K128、08-K1–K9。
- [x] 2026-10-24 至 10-31：锁定 fanhao 飞特主线、补齐 10 个 ONNX 模型与回退镜像、完成 CAD v2.2 只读审计与电控下单。

---

## 待完成

按当前推荐执行顺序排列（已完成项与重复旧待办已清理）：

- [ ] **T1（最高优先｜基线收尾）** 补测低速前后/左右转、网页卸力与失联行为，将实测标定、版本号与含电池整机称重回填至 [01_BOM与实机台账](01_docs/01_BOM与实机台账.md)；备份板端 `/etc/robot/` 配置并制作整卡冷备份。
- [ ] **T2（近期重点｜摄像头）** 按实测镜头直径修改眼圈/面板副本并少量打印验配，接好 FPC 后修改 `/etc/robot/robotd.toml` 切 `source="camera"` 验收实采画面。
- [ ] **T3（近期重点｜ToF）** 按 [ToF 接线图](http://127.0.0.1:18080/tof-wiring.html) 用 `SH1.0 4P` 接 HAT J5，万用表复核 3.3 V 后验收 `0x29` 与 Studio 测距。
- [ ] **T4（音频与交互）** 实测本地音效页起声延迟并评估内嵌进 Studio；后续核对 HAT 麦克风录音与 [xiaozhi_linux_rs](90_archive/xiaozhi_linux_rs/) 独立云对话集成。
- [ ] **T5（多动作与机械扩展）** 首走基线备份后，承托分级验收普通脚底倒地恢复（VelStand）与坐站等成品动作；处理嘉立创风扇上壳与滑轮支架两单审核（或改桌面 FDM），滑轮鞋单独验收。
- [ ] **T6（自训练线）** 在 Jetson 运行 `train_joint_distill.py` 首批 300 轮四教师蒸馏，评估动作完成度与连续切换；走通带合同 ONNX 导出、PT/ONNX 一致性与 Sim2Real 复验。
- [ ] **T7（链路排查）** 对比 `xlx` 同网地址与 Tailscale 的 Studio 访问稳定性，核对 ZERO PCB/Wi-Fi 批次与根分区扩容状态。

---

# 08_local_web

目标：Windows 登录后自动提供 Microduck 本地调试与演示网页，进程异常退出后自动恢复；另提供独立实机音效脚本 `duck_sounds.py`。

## 基准与结论

### A. 入口与管理

| 对象 | 入口 / 位置 | 作用 |
|---|---|---|
| 舵机调试台 | http://127.0.0.1:8080/ | 接微雪 Adapter A 调实机或 3D 模拟展示 |
| Studio 演示页 | http://127.0.0.1:18080/ | 模拟机器人后端（含 `/tof-wiring.html` 接线图） |
| 实机音效页 | `python 08_local_web/duck_sounds.py` → http://127.0.0.1:8091/ | 经 SSH 触发板端 8 种音效（需手动启动） |
| 计划任务与手动启动 | 任务名 `Microduck-Local-Web` · [Start-Microduck.cmd](08_local_web/Start-Microduck.cmd) | 登录自启、每分钟补启动、Job Object 级联清理子进程 |
| 运行日志 | `08_local_web/logs/` | `supervisor.log`、`servo.log`、`studio.log` |

- **08-K1**：独立 Python 3.12.14 环境位于 `08_local_web/python/`（已被 `.gitignore` 排除，仅源码进 Git），监听 `127.0.0.1` 回环地址，普通用户权限后台运行。
- **08-K2**：守护程序 `supervise.py` 通过 `KILL_ON_JOB_CLOSE` 管理子进程；子进程异常约 3.2 s 自动重建，守护退出后约 1 min 由计划任务拉起。

停用、停止或重新启用自启任务：

```powershell
Disable-ScheduledTask -TaskName 'Microduck-Local-Web'
Stop-ScheduledTask -TaskName 'Microduck-Local-Web'
Enable-ScheduledTask -TaskName 'Microduck-Local-Web'
```

## 已完成

- [x] 2026-11-10：部署独立运行环境、注册登录自启计划任务并完成故障恢复与子进程清理验证。
- [x] 2026-11-14：新增实机独立音效脚本 `08_local_web/duck_sounds.py`。
- [x] 2026-12-01：清理 23.9 MB 历史轮转日志 `logs/servo.log.1`，服务保持无中断运行。

## 待完成

- [ ] **08-T1** 下次重启电脑登录后复核 `:8080` 与 `:18080` 自动可用。
