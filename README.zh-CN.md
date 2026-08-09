# Finder Folder Sizes

[English README](README.md)

Finder Folder Sizes 提供 `finder-sizes` macOS 命令，用于为当前文件夹及其下方已有的 Finder 列表视图设置启用 **计算所有大小（Calculate all sizes）**。

它适合希望在 Finder“大小”列中查看文件夹大小、但不想逐个文件夹打开“显示查看选项”的用户。

## 功能

- 处理存放在父目录 `.DS_Store` 中的当前文件夹设置。
- 递归扫描当前目录下已经存在的 `.DS_Store`。
- 支持 `lsvp`、`lsvP` 和 macOS 26 的 `lsvC` 列表视图记录。
- 只启用 `calculateAllSizes`，保留排序、分组、列、图标大小、文字大小等其他 Finder 设置。
- 不创建 `.DS_Store`，也不创建新的列表视图记录。
- 只修改目标布尔值在现有二进制 plist 中的对象引用。
- 写入前关闭目标范围内的 Finder 窗口，让旧缓存先落盘。
- 仅在实际发生修改时重启 Finder，并在重启后验证设置是否持久化。
- 提供安全确认、运行加载动画和最终统计报告。
- 不跟随符号链接递归到其他位置。
- 附带可选的 Automator Finder 快速操作。

## 依赖

- macOS 与 Finder
- Python 3.10 或更高版本
- [`ds-store`](https://pypi.org/project/ds-store/) 1.3.3
- macOS 内置命令：`osascript`、`killall`

当前实现已在 macOS 26.5.2 上验证。

## 安装

克隆仓库：

```bash
git clone https://github.com/Jingyuan-Zheng/finder-folder-sizes.git
cd finder-folder-sizes
```

安装 Python 依赖：

```bash
python3 -m pip install --user --break-system-packages -r requirements.txt
```

安装命令：

```bash
mkdir -p ~/.local/bin
install -m 755 finder-sizes ~/.local/bin/finder-sizes
```

如果 `~/.local/bin` 不在 `PATH` 中，将以下内容加入 `~/.zshrc`：

```bash
export PATH="$HOME/.local/bin:$PATH"
```

然后打开新终端，或运行：

```bash
source ~/.zshrc
```

## 使用

进入目标目录后运行：

```bash
cd '/Volumes/Backup Apple/Archive'
finder-sizes
```

命令会先显示英文安全提示。只有输入 `y` 或 `yes` 才会继续；直接回车或输入其他内容会取消，且不修改任何文件。

## Finder 快速操作（Automator）

仓库附带可选的 **Finder Folder Sizes** 快速操作，适合希望从 Finder 右键菜单执行的用户。

完成上方命令和 Python 依赖的安装后，在仓库根目录执行：

```bash
chmod +x install-quick-action.sh
./install-quick-action.sh
```

在 Finder 中选中文件或文件夹，然后选择「快速操作」或「服务」→ `Finder Folder Sizes`。

- 选中文件夹时，处理该文件夹本身。
- 选中文件时，处理其父文件夹。
- 多选时会按目标文件夹去重。
- 它会先显示 Continue / Cancel 确认窗口；确认后显示与命令相同、从 `Root:` 开始的结果。由于快速操作已经确认过，内部的命令行 WARNING 不会重复显示。
- 运行时会从 `PATH` 寻找 `finder-sizes`，并自动寻找可导入 `ds_store` 的 Python；不会依赖维护者本机的 Python 路径。

如未立刻在菜单中出现，可退出并重新打开 Finder 一次。仅移除快速操作：

```bash
rm -rf "$HOME/Library/Services/Finder Folder Sizes.workflow"
/System/Library/CoreServices/pbs -flush
```

## 工作原理

Finder 通常将“当前文件夹本身”的查看设置保存在父目录的 `.DS_Store` 中，并以当前文件夹名称作为记录名。后代文件夹的查看设置则位于所选目录树中已有的 `.DS_Store` 文件里。

对于已有的 `lsvp`、`lsvP` 或 `lsvC` 二进制 plist 记录，工具会定位 `calculateAllSizes`。当值为 false 时，只将该值的对象引用改为载荷中已有、等长的 true 对象引用；文件长度和其他逻辑设置保持不变。

Finder 还会在进程内缓存查看设置。因此工具会先关闭目标范围内的 Finder 窗口。如果发生修改，它会强制重启 Finder，并重新读取受影响记录，确认设置没有被旧缓存覆盖。

## 安全说明

- Finder 正在复制或移动文件时不要运行本命令；成功修改后会强制重启 Finder。
- 工具修改的是 Finder 元数据，不会修改 Finder 中显示的普通文件或文件夹内容。
- 只修改已有的相关记录；没有保存列表视图设置的文件夹会被跳过。
- 大型目录或外置硬盘的大小计算可能需要较长时间，Finder 在计算过程中可能暂时显示 `--`。
- 工具会验证每个计划修改的字节，但重要磁盘仍应保持正常备份。

## 卸载

删除命令：

```bash
rm ~/.local/bin/finder-sizes
```

可选：删除 Python 依赖：

```bash
python3 -m pip uninstall ds-store
```

## 开发与测试

运行单元测试：

```bash
python3 -m unittest discover -s tests -v
```

检查语法：

```bash
python3 -m py_compile finder-sizes
```

测试覆盖二进制 plist 对象引用修改、共享布尔对象、已经启用的记录及字段缺失情况。

## 许可证

[MIT](LICENSE) © 2026 Jingyuan Zheng
