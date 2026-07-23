# 独立容器部署（外置 PostgreSQL）

此示例分别运行 Caddy、Baserow backend、web frontend、Celery worker、Celery
export worker、Celery beat 和 Redis。PostgreSQL 使用服务器外已有的实例，因此
Compose 中没有 `db` 服务。

## 前置条件

- Docker Engine 和 `docker compose` 插件。
- PostgreSQL 14 或更高版本（推荐 15+）。
- PostgreSQL 地址能从 Docker 容器访问，防火墙和 `pg_hba.conf` 已允许连接。
- 数据库和用户已创建，Baserow 用户是数据库 owner 或至少有创建、修改表和索引
  的权限。
- `pgvector` 0.8.1+ 是可选项；企业版 AI 知识库需要它。

数据库初始化示例（请替换用户名、数据库名和密码）：

```sql
CREATE USER baserow WITH PASSWORD 'CHANGE_ME';
CREATE DATABASE baserow OWNER baserow ENCODING 'UTF8';
\c baserow
-- PostgreSQL 已安装 pgvector 时可启用：
CREATE EXTENSION IF NOT EXISTS vector;
```

## 部署

将本目录整体复制到服务器，然后执行：

```bash
cp .env.example .env
chmod 600 .env
chmod +x baserow.sh
```

编辑 `.env`，至少替换两个密钥、PostgreSQL 连接信息、Redis 密码、
`BASEROW_PUBLIC_URL`。示例默认使用已发布的简体中文 `v1.0.0` backend 和 web
frontend 镜像；发布标签包含开头的 `v`，不能写成 `1.0.0`。生产环境不要使用
未固定的 `latest`。

`.env` 中包含 `#`、空格或 `$` 的值应使用单引号包住，避免被 Compose 当作
注释或变量插值；使用 `openssl rand -hex 32` 生成的密钥不需要额外转义。

启动和管理：

```bash
./baserow.sh start
./baserow.sh status
./baserow.sh restart
./baserow.sh stop
```

首次启动时 backend 会自动执行数据库迁移。查看日志可直接运行：

```bash
docker compose --env-file .env logs -f --tail=200
```

修改 Compose 或 `.env` 后，运行 `./baserow.sh start` 让 Compose 按新配置重建
有变化的容器；`restart` 只重启现有容器。

## HTTPS

如果域名 DNS 已指向服务器，并且 80、443 端口可从公网访问：

```dotenv
BASEROW_PUBLIC_URL=https://baserow.example.com
BASEROW_CADDY_ADDRESSES=:443
```

Caddy 将自动申请和续期证书。如果服务器前面已有 Nginx、Traefik 或云负载均衡，
可将 `HOST_PUBLISH_IP` 改为 `127.0.0.1`，使用内部 HTTP 地址转发到
`WEB_FRONTEND_PORT`，并确保代理支持 `/ws/` 的 WebSocket 升级。

## 数据与备份

上传文件、Redis 数据和 Caddy 证书保存在 Docker named volumes 中。PostgreSQL
不在这个 Compose 项目内，`stop` 不会停止或备份外置数据库。生产环境必须单独
配置 PostgreSQL 和 `media` volume 的定期备份。
