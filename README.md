# AAI 数据集管理系统

面向共享 Linux 服务器的中文数据目录。每位用户通过 SSH 启动自己的本地网页进程，共用 SQLite 目录库。支持上传、自动发现、主题搜索、文件预览、收藏和按编号取路径。

## 从空库启动

需要 Linux、glibc 的 renameat2、Python 3.8+ 和至少 1 GiB 可用空间。建议使用受维护的 Python 版本。克隆到独立目录后运行：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest -v
.venv/bin/python init.py
.venv/bin/python -I web 8765
```

在同机浏览器打开输出的完整网址。远程使用时，在客户端运行以下命令，把 HOST 和安装路径替换成实际值。

```bash
ssh -t -o ExitOnForwardFailure=yes -L 127.0.0.1:8765:127.0.0.1:8765 user@HOST 'cd /path/to/hub && .venv/bin/python -I web 8765'
```

Windows 可设置 AAI_HOST（SSH 配置别名，含端口）和 AAI_ROOT（不含空格的安装路径），再运行 AAI.cmd。网址包含临时访问令牌，请勿分享或将服务暴露到公网。结束时按 Ctrl+C。

## 使用与边界

- 网页上传核对文件数和字节数后发布。大文件可通过 rsync 或 SFTP 传到 data/.名称@版本，传完改名为 名称@版本。自动发现仅覆盖第一层，在查询或空闲页面轮询时运行。外部传输完整性需自行确认。
- data/ 默认可预览。额外目录由管理员在 preview-roots.json 中填写绝对路径的 JSON 数组，授权包含子目录。预览遵循当前账号权限，跳过软链和隐藏文件。
- MinIO 只登记对象地址。版本标签与记录编号均不能保证数据内容不可变。

```bash
./hub list
./hub path '名称@版本'
./hub path '#1'
./hub add --help
./hub edit --help
./hub backup
```

## 多用户部署

初始化默认仅供安装者使用。管理员先创建可信用户组，将成员加入并让其重新登录。以下示例在全新安装目录执行，需要 setfacl。确保成员能遍历父目录、读取代码和运行 Python 环境，代码、配置及依赖仅管理员可写。

```bash
sudo chgrp dataset-hub . db data db/catalog.db preview-roots.json
sudo chmod 2750 .
sudo chmod 2770 db
sudo chmod 3770 data
sudo chmod 660 db/catalog.db
sudo chmod 640 preview-roots.json
sudo setfacl -d -m u::rwx,g::rwx,o::--- data db
chmod 700 backups
```

共享组成员可以直接修改 SQLite，操作记录仅用于协作追踪。上传目录内部的文件可被其他成员修改。GitHub 仓库权限与服务器账号权限独立。

## 维护与发布

- hub 负责命令行，catalog_sync.py 负责发现与解析，web 和 ui3.html 负责接口与页面，init.py 定义新库结构。
- 在独立分支修改，运行测试后提交 PR。结构变更需同时提供旧库迁移与回滚步骤。请勿提交真实数据、凭据、备份或预览白名单。
- 已有部署先执行 ./hub backup，将备份及配置另存异盘。备份只包含元数据。先在副本验证升级，再停止网页会话，更新审核过的源码与依赖并重启。旧部署的 lib/ 优先于虚拟环境，升级依赖时需一并核对。
- 回滚时停止所有写入，恢复旧代码及对应数据库备份到 db/catalog.db，恢复组权限，执行 SQLite PRAGMA integrity_check 并测试路径查询。生产目录禁止执行 git clean 或重新初始化。
